import { onBeforeUnmount, onDeactivated, ref } from 'vue'

/** Records the microphone and hands over the sound as a data URL. */
export function useRecorder(maxSeconds: number, onRecorded: (recording: string) => void) {
	const isRecording = ref(false)
	const seconds = ref(0)
	const error = ref('')
	let recorder: MediaRecorder | undefined
	let timer: ReturnType<typeof setInterval> | undefined

	async function start() {
		error.value = ''
		let stream: MediaStream
		try {
			stream = await navigator.mediaDevices.getUserMedia({ audio: true })
		} catch {
			error.value = 'Allow the microphone, then try again.'
			return
		}
		const chunks: Blob[] = []
		const mediaRecorder = new MediaRecorder(stream, { audioBitsPerSecond: 32000 })
		mediaRecorder.ondataavailable = (event) => chunks.push(event.data)
		mediaRecorder.onstop = () => {
			release()
			isRecording.value = false
			const reader = new FileReader()
			reader.onload = () => onRecorded(reader.result as string)
			reader.readAsDataURL(new Blob(chunks, { type: mediaRecorder.mimeType }))
		}
		recorder = mediaRecorder
		mediaRecorder.start()
		isRecording.value = true
		seconds.value = 0
		timer = setInterval(() => {
			seconds.value += 1
			if (seconds.value >= maxSeconds) mediaRecorder.stop()
		}, 1000)
	}

	function stop() {
		recorder?.stop()
	}

	function release() {
		clearInterval(timer)
		recorder?.stream.getTracks().forEach((track) => track.stop())
	}

	onDeactivated(() => {
		if (isRecording.value) stop()
	})

	onBeforeUnmount(() => {
		if (recorder) recorder.onstop = null
		release()
	})

	return { isRecording, seconds, error, start, stop }
}
