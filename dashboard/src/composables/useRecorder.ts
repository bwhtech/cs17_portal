import { onBeforeUnmount, onDeactivated, ref, shallowRef } from 'vue'

/** Nobody says a sentence faster. A shorter one is a second tap, or a phone that ended the recording. */
const SHORTEST_MS = 1000

/** Records the microphone and hands over the sound as a data URL. */
export function useRecorder(maxSeconds: number, onRecorded: (recording: string) => void) {
	/** The tap was heard, but the microphone is not on yet. */
	const isStarting = ref(false)
	/** The browser asks the student for the microphone. */
	const isAsking = ref(false)
	const isRecording = ref(false)
	const seconds = ref(0)
	const error = ref('')
	const microphone = shallowRef<MediaStream>()
	let recorder: MediaRecorder | undefined
	let timer: ReturnType<typeof setInterval> | undefined

	let startedAt = 0
	/** Goes up when the student leaves, so that a late permission starts nothing. */
	let visit = 0

	async function start() {
		if (isStarting.value) return
		isStarting.value = true
		const mine = visit
		error.value = ''
		// A browser that knows the answer gives it at once, without a question.
		const question = setTimeout(() => (isAsking.value = true), 400)
		let stream: MediaStream
		try {
			stream = await navigator.mediaDevices.getUserMedia({ audio: true })
		} catch {
			error.value = 'Allow the microphone, then try again.'
			return
		} finally {
			clearTimeout(question)
			isStarting.value = isAsking.value = false
		}
		if (mine !== visit) return stream.getTracks().forEach((track) => track.stop())
		const chunks: Blob[] = []
		const mediaRecorder = new MediaRecorder(stream, { audioBitsPerSecond: 32000 })
		mediaRecorder.ondataavailable = (event) => chunks.push(event.data)
		mediaRecorder.onstop = () => {
			release()
			isRecording.value = false
			if (isTooShort()) {
				error.value = 'The microphone stopped too soon. Try again.'
				return
			}
			const reader = new FileReader()
			reader.onload = () => onRecorded(reader.result as string)
			reader.readAsDataURL(new Blob(chunks, { type: mediaRecorder.mimeType }))
		}
		recorder = mediaRecorder
		microphone.value = stream
		mediaRecorder.start()
		startedAt = performance.now()
		isRecording.value = true
		seconds.value = 0
		timer = setInterval(() => {
			seconds.value += 1
			if (seconds.value >= maxSeconds) mediaRecorder.stop()
		}, 1000)
	}

	function stop() {
		if (!isTooShort()) recorder?.stop()
	}

	function isTooShort() {
		return performance.now() - startedAt < SHORTEST_MS
	}

	function release() {
		clearInterval(timer)
		microphone.value = undefined
		recorder?.stream.getTracks().forEach((track) => track.stop())
	}

	onDeactivated(() => {
		visit += 1
		if (isRecording.value) recorder?.stop()
	})

	onBeforeUnmount(() => {
		visit += 1
		if (recorder) recorder.onstop = null
		release()
	})

	return { isStarting, isAsking, isRecording, seconds, microphone, error, start, stop }
}
