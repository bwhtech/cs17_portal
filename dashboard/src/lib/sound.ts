export interface Sound {
	url: string
	seconds: number
	/** Loudness from 0 to 1, one for each bar. */
	bars: number[]
}

const LOW_RATE = 8000

/** Fetches a whole recording, so that it can be drawn, and seeking works without range requests. */
export async function loadSound(src: string, barCount: number): Promise<Sound> {
	const response = await fetch(src)
	if (!response.ok) throw new Error(`The recording did not load: ${response.status}`)
	const blob = await response.blob()
	// A low sample rate keeps a long recording small in memory.
	const context = new OfflineAudioContext(1, 1, LOW_RATE)
	const decoded = await context.decodeAudioData(await blob.arrayBuffer())
	return {
		url: URL.createObjectURL(blob),
		seconds: decoded.duration,
		bars: measureBars(decoded.getChannelData(0), barCount),
	}
}

function measureBars(samples: Float32Array, barCount: number): number[] {
	const size = Math.max(1, Math.floor(samples.length / barCount))
	const bars = Array.from({ length: barCount }, (_, bar) => {
		let sum = 0
		for (const sample of samples.subarray(bar * size, (bar + 1) * size)) sum += sample * sample
		return Math.sqrt(sum / size)
	})
	const loudest = Math.max(...bars) || 1
	return bars.map((bar) => bar / loudest)
}
