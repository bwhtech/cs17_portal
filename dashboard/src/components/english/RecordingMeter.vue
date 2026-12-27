<template>
	<div class="flex items-center gap-3">
		<span v-if="isStill" class="lucide-mic size-5 shrink-0 text-ink-red-7" aria-hidden="true" />
		<div v-else class="flex h-8 items-center gap-1" aria-hidden="true">
			<span
				v-for="(bar, index) in bars"
				:key="index"
				class="h-full w-1.5 rounded-full bg-surface-red-6"
				:style="{ transform: `scaleY(${bar})` }"
			/>
		</div>
		<span role="timer" aria-label="Recording time" class="text-sm tabular-nums text-ink-gray-7">
			{{ clock(seconds) }} / {{ clock(maxSeconds) }}
		</span>
	</div>
</template>

<script setup lang="ts">
import { onBeforeUnmount, shallowRef } from 'vue'
import { useAnimationFrame } from '@/composables/useAnimationFrame'
import { clock } from './english'

const SHAPE = [0.5, 0.8, 1, 0.7, 0.45]
const QUIET = 0.3
const isStill = window.matchMedia('(prefers-reduced-motion: reduce)').matches

const props = defineProps<{ microphone: MediaStream; seconds: number; maxSeconds: number }>()

const context = new AudioContext()
const analyser = context.createAnalyser()
analyser.fftSize = 512
context.createMediaStreamSource(props.microphone).connect(analyser)
const samples = new Float32Array(analyser.fftSize)

const bars = shallowRef(SHAPE.map(() => QUIET))
let level = 0

/** Shows that the microphone hears something. */
useAnimationFrame(() => {
	if (isStill) return
	analyser.getFloatTimeDomainData(samples)
	const loudness = Math.sqrt(samples.reduce((sum, x) => sum + x * x, 0) / samples.length)
	level += (Math.min(1, loudness * 7) - level) * 0.3
	bars.value = SHAPE.map((share) => QUIET + (1 - QUIET) * share * level)
})
onBeforeUnmount(() => void context.close())
</script>
