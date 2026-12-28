import { onBeforeUnmount, onMounted, ref, shallowRef } from 'vue'
import { onBeforeRouteLeave } from 'vue-router'
import { useCall } from 'frappe-ui'
import type { SupportedVoice, VoiceConversation } from '@elevenlabs/client'
import { frappeErrorMessage } from '@/lib/frappeError'
import { trySubmit } from '@/lib/trySubmit'

interface StartedCall {
	call: string
	token: string
	voice_id: string
	/** The second voice, for the person in the scene. */
	partner_voice: SupportedVoice | null
	/** Seconds into the call when the tutor should start to finish. */
	wrap_up_after: number
	max_seconds: number
	variables: Record<string, string | number>
}

export interface SpokenLine {
	id: number
	who: 'tutor' | 'partner' | 'me'
	text: string
}

// The tutor's instructions say to wait for this before finishing.
const TIME_IS_NEARLY_OVER = 'Time is nearly over. Start the Ending now.'

/** "asking": the browser waits for the student to allow the microphone. */
export type CallStatus = 'idle' | 'asking' | 'connecting' | 'live'

/** How loud each side is now, from 0 to 1. */
export interface VoiceLevels {
	tutor: number
	me: number
}

// The tutor pauses for up to 1.2 seconds inside a sentence. The turn is the student's only after that.
const PAUSE_MS = 1300
/** ElevenLabs ends the call at the limit. The page does it only if that did not reach the student. */
const LATE_SECONDS = 15
/** Long enough to read who comes next. Nobody talks and the microphone is off. */
const CHANGE_MS = { scene: 2600, lesson: 1600 }
// The tutor puts this around the words of the person they play. The page never shows it.
const PARTNER_WORDS = /<Partner>([\s\S]*?)(?:<\/Partner>|$)/

export function useEnglishCall(tutorName: () => string, onEnded: () => void) {
	const status = ref<CallStatus>('idle')
	const tutorIsSpeaking = ref(false)
	const isMuted = ref(false)
	const lines = ref<SpokenLine[]>([])
	const seconds = ref(0)
	const error = ref('')
	const isInScene = ref(false)
	const sceneChange = ref<'scene' | 'lesson' | null>(null)

	const conversation = shallowRef<VoiceConversation>()
	let callName = ''
	/** Goes up with every start and cancel, so that an old attempt knows it is over. */
	let attempt = 0
	let timer: ReturnType<typeof setInterval> | undefined
	let isVoiceOn = false
	let pause: ReturnType<typeof setTimeout> | undefined

	const startCall = useCall<StartedCall, Record<string, never>>({
		url: '/api/v2/method/cs17_portal.english_call.start_call',
		method: 'POST',
		immediate: false,
	})
	const finishCall = useCall<null, { call: string; dropped: boolean; seconds: number }>({
		url: '/api/v2/method/cs17_portal.english_call.finish_call',
		method: 'POST',
		immediate: false,
	})

	async function start() {
		if (status.value !== 'idle') return
		const mine = ++attempt
		const isCancelled = () => mine !== attempt
		status.value = 'connecting'
		error.value = ''
		lines.value = []
		seconds.value = 0
		isMuted.value = false
		isInScene.value = false
		// Asked for first, so a blocked microphone does not use up one of the day's tries.
		// A browser that knows the answer gives it at once, without a question.
		const question = setTimeout(() => {
			if (!isCancelled()) status.value = 'asking'
		}, 400)
		const hasMicrophone = await canUseMicrophone()
		clearTimeout(question)
		if (isCancelled()) return
		status.value = 'connecting'
		if (!hasMicrophone) return fail('Allow the microphone, then start again.')

		const started = await trySubmit(startCall, {})
		if (isCancelled()) return started ? void reportEnd(started.call) : undefined
		if (!started) return fail(frappeErrorMessage(startCall.error, noAnswer()))
		callName = started.call
		// The tutor talks first. Without this the page says "Your turn" until the first sound.
		tutorIsSpeaking.value = true
		try {
			await connect(started, isCancelled)
		} catch {
			if (isCancelled()) return
			fail(noAnswer())
			void reportEnd(takeCallName())
		}
	}

	async function connect(started: StartedCall, isCancelled: () => boolean) {
		const { VoiceConversation } = await import('@elevenlabs/client')
		const session = await VoiceConversation.startSession({
			conversationToken: started.token,
			connectionType: 'webrtc',
			dynamicVariables: started.variables,
			overrides: {
				tts: {
					voiceId: started.voice_id,
					supportedVoices: started.partner_voice ? [started.partner_voice] : undefined,
				},
			},
			stripAudioTags: true,
			clientTools: {
				open_scene: () => changeScene('scene'),
				close_scene: () => changeScene('lesson'),
			},
			onModeChange: ({ mode }) => setVoice(mode === 'speaking'),
			onMessage: ({ message, role }) => {
				// Every second part is what stood inside the partner's label.
				message.split(PARTNER_WORDS).forEach((part, index) => {
					const text = part.trim()
					const who = role === 'user' ? 'me' : index % 2 ? 'partner' : 'tutor'
					// Silence comes as "...".
					if (/[^\s.…]/.test(text)) lines.value.push({ id: lines.value.length, who, text })
				})
			},
			onDisconnect: ({ reason }) => {
				if (isCancelled()) return
				const dropped = reason === 'error'
				if (dropped) error.value = 'The call dropped. You can call again.'
				void end(dropped)
			},
		})
		if (isCancelled()) return void session.endSession()
		conversation.value = session
		status.value = 'live'
		timer = setInterval(() => {
			seconds.value += 1
			if (seconds.value === started.wrap_up_after)
				conversation.value?.sendContextualUpdate(TIME_IS_NEARLY_OVER)
			if (seconds.value === started.max_seconds + LATE_SECONDS) void session.endSession()
		}, 1000)
	}

	/** The tutor asks for this and stays silent until it is done. */
	async function changeScene(to: 'scene' | 'lesson') {
		await until(() => !tutorIsSpeaking.value)
		sceneChange.value = to
		isInScene.value = to === 'scene'
		conversation.value?.setMicMuted(true)
		await wait(CHANGE_MS[to])
		sceneChange.value = null
		conversation.value?.setMicMuted(isMuted.value)
		return 'The student sees it. Go on now.'
	}

	function toggleMute() {
		isMuted.value = !isMuted.value
		conversation.value?.setMicMuted(isMuted.value)
	}

	function setVoice(isOn: boolean) {
		isVoiceOn = isOn
		clearTimeout(pause)
		if (isOn) tutorIsSpeaking.value = true
		else pause = setTimeout(() => (tutorIsSpeaking.value = false), PAUSE_MS)
	}

	function levels(): VoiceLevels {
		const call = conversation.value
		if (!call) return { tutor: 0, me: 0 }
		return {
			tutor: isVoiceOn ? loudness(call.getOutputVolume()) : 0,
			me: isVoiceOn || isMuted.value ? 0 : loudness(call.getInputVolume()),
		}
	}

	/** Only until the tutor picks up. After that the tutor or the time limit ends the call. */
	function cancel() {
		if (status.value === 'live') return
		attempt += 1
		status.value = 'idle'
		tutorIsSpeaking.value = false
		if (callName) void reportEnd(takeCallName())
	}

	function takeCallName(): string {
		const call = callName
		callName = ''
		return call
	}

	const noAnswer = () => `${tutorName()} did not pick up. Try again in a minute.`

	function fail(message: string) {
		error.value = message
		status.value = 'idle'
	}

	async function end(dropped: boolean) {
		if (!callName) return
		clearInterval(timer)
		clearTimeout(pause)
		conversation.value = undefined
		status.value = 'idle'
		tutorIsSpeaking.value = isVoiceOn = false
		sceneChange.value = null
		await reportEnd(takeCallName(), dropped)
	}

	async function reportEnd(call: string, dropped = false) {
		await trySubmit(finishCall, { call, dropped, seconds: seconds.value })
		onEnded()
	}

	const isLive = () => status.value === 'live'
	function warnBeforeUnload(event: BeforeUnloadEvent) {
		if (isLive()) event.preventDefault()
	}
	// The browser's Back button would end the call too.
	onBeforeRouteLeave(() => !isLive())
	onMounted(() => window.addEventListener('beforeunload', warnBeforeUnload))
	onBeforeUnmount(() => {
		window.removeEventListener('beforeunload', warnBeforeUnload)
		cancel()
		void conversation.value?.endSession()
	})

	return {
		status,
		tutorIsSpeaking,
		isMuted,
		lines,
		seconds,
		error,
		isInScene,
		sceneChange,
		levels,
		start,
		toggleMute,
		cancel,
	}
}

/** Normal speech measures about 0.1 to 0.35. */
function loudness(volume: number): number {
	return Math.min(1, volume * 3)
}

const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms))

/** Gives up after a while, so that a missed event cannot hold up the call. */
async function until(isTrue: () => boolean, tries = 60) {
	while (!isTrue() && tries--) await wait(100)
}

async function canUseMicrophone(): Promise<boolean> {
	try {
		const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
		stream.getTracks().forEach((track) => track.stop())
		return true
	} catch {
		return false
	}
}
