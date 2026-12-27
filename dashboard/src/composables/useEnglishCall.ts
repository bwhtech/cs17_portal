import { onBeforeUnmount, ref, shallowRef } from 'vue'
import { useCall } from 'frappe-ui'
import type { VoiceConversation } from '@elevenlabs/client'
import { frappeErrorMessage } from '@/lib/frappeError'
import { trySubmit } from '@/lib/trySubmit'

interface StartedCall {
	call: string
	token: string
	speed: number
	voice_id: string
	/** Seconds into the call when the tutor should start to finish. */
	wrap_up_after: number
	variables: Record<string, string | number>
}

export interface SpokenLine {
	id: number
	who: 'tutor' | 'me'
	text: string
}

// The tutor's instructions say to wait for this before finishing.
const TIME_IS_NEARLY_OVER = 'Time is nearly over. Start the Ending now.'
/** How loud each side is now, from 0 to 1. */
export interface VoiceLevels {
	tutor: number
	me: number
}

// The tutor pauses for up to 1.2 seconds inside a sentence. The turn is the student's only after that.
const PAUSE_MS = 1300
const NO_ANSWER = 'The tutor did not pick up. Try again in a minute.'

export function useEnglishCall(onEnded: () => void) {
	const status = ref<'idle' | 'connecting' | 'live'>('idle')
	const tutorIsSpeaking = ref(false)
	const isMuted = ref(false)
	const lines = ref<SpokenLine[]>([])
	const seconds = ref(0)
	const error = ref('')

	const conversation = shallowRef<VoiceConversation>()
	let callName = ''
	let timer: ReturnType<typeof setInterval> | undefined
	let isVoiceOn = false
	let pause: ReturnType<typeof setTimeout> | undefined

	const startCall = useCall<StartedCall, Record<string, never>>({
		url: '/api/v2/method/cs17_portal.english_call.start_call',
		method: 'POST',
		immediate: false,
	})
	const finishCall = useCall<null, { call: string }>({
		url: '/api/v2/method/cs17_portal.english_call.finish_call',
		method: 'POST',
		immediate: false,
	})

	async function start() {
		if (status.value !== 'idle') return
		status.value = 'connecting'
		error.value = ''
		lines.value = []
		seconds.value = 0
		isMuted.value = false
		// Asked for first, so a blocked microphone does not use up one of the day's tries.
		if (!(await canUseMicrophone())) return fail('Allow the microphone, then start again.')

		const started = await trySubmit(startCall, {})
		if (!started) return fail(frappeErrorMessage(startCall.error, NO_ANSWER))
		callName = started.call
		try {
			await connect(started)
		} catch {
			fail(NO_ANSWER)
			void reportEnd()
		}
	}

	async function connect(started: StartedCall) {
		const { VoiceConversation } = await import('@elevenlabs/client')
		conversation.value = await VoiceConversation.startSession({
			conversationToken: started.token,
			connectionType: 'webrtc',
			dynamicVariables: started.variables,
			overrides: { tts: { speed: started.speed, voiceId: started.voice_id } },
			onModeChange: ({ mode }) => setVoice(mode === 'speaking'),
			onMessage: ({ message, role }) =>
				lines.value.push({
					id: lines.value.length,
					who: role === 'agent' ? 'tutor' : 'me',
					text: message,
				}),
			onDisconnect: ({ reason }) => {
				if (reason === 'error') error.value = 'The call dropped. You can call again.'
				void end()
			},
		})
		status.value = 'live'
		timer = setInterval(() => {
			seconds.value += 1
			if (seconds.value === started.wrap_up_after)
				conversation.value?.sendContextualUpdate(TIME_IS_NEARLY_OVER)
		}, 1000)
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

	function hangUp() {
		void conversation.value?.endSession()
	}

	function fail(message: string) {
		error.value = message
		status.value = 'idle'
	}

	async function end() {
		if (!callName) return
		clearInterval(timer)
		clearTimeout(pause)
		conversation.value = undefined
		status.value = 'idle'
		tutorIsSpeaking.value = isVoiceOn = false
		await reportEnd()
	}

	async function reportEnd() {
		const call = callName
		callName = ''
		await trySubmit(finishCall, { call })
		onEnded()
	}

	onBeforeUnmount(hangUp)

	return {
		status,
		tutorIsSpeaking,
		isMuted,
		lines,
		seconds,
		error,
		levels,
		start,
		toggleMute,
		hangUp,
	}
}

/** Normal speech measures about 0.1 to 0.35. */
function loudness(volume: number): number {
	return Math.min(1, volume * 3)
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
