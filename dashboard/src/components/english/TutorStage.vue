<template>
	<div class="stage relative w-full shrink-0" aria-hidden="true">
		<svg viewBox="0 0 1000 200" preserveAspectRatio="none" class="absolute inset-0 size-full">
			<g
				v-for="side in [1, -1]"
				:key="side"
				:transform="side === 1 ? undefined : 'translate(1000 0) scale(-1 1)'"
			>
				<path
					v-for="(curve, i) in curves"
					:key="i"
					:d="curve"
					class="wave"
					:stroke="`var(--ink-${i % 2 ? 'teal' : tutor.color}-5)`"
					fill="none"
					:opacity="0.85 - i * 0.066"
				/>
			</g>
		</svg>
		<div ref="bird" class="bird relative mx-auto h-full">
			<component :is="tutor.avatar" :asleep="asleep" class="size-full" />
			<svg class="absolute inset-0 size-full overflow-visible" viewBox="0 0 220 204">
				<path d="M5 19q1 14 12 15Q6 35 5 49Q4 35-7 34Q4 33 5 19" fill="#ffb332" />
				<path
					d="M204 45l7 -12m4 23 14 -5"
					fill="none"
					:stroke="`var(--ink-${tutor.color}-5)`"
					stroke-width="5"
					stroke-linecap="round"
				/>
				<circle cx="197" cy="170" r="4" fill="#ffb332" />
			</svg>
		</div>
	</div>
</template>
<script setup lang="ts">
import { computed, shallowRef, useTemplateRef } from 'vue'
import { useAnimationFrame } from '@/composables/useAnimationFrame'
import type { VoiceLevels } from '@/composables/useEnglishCall'
import { CHARACTERS, type CharacterName } from './characters'

const props = defineProps<{
	character: CharacterName
	levels: () => VoiceLevels
	asleep: boolean
}>()
const tutor = computed(() => CHARACTERS[props.character])
const bird = useTemplateRef('bird')
const still = window.matchMedia('(prefers-reduced-motion: reduce)')
let voice = 0
let me = 0
let last = 0
const curves = shallowRef(waves(0, 0))

useAnimationFrame((time) => {
	if (!bird.value || time - last < 32 || still.matches) return
	last = time
	const volume = props.levels()
	voice += (volume.tutor - voice) * 0.32
	me += (volume.me - me) * 0.24
	const t = time / 1000
	const style = bird.value.style
	style.setProperty('--open', voice * 10 + 'px')
	style.setProperty('--voice', String(voice * 1.35))
	style.transform = `translateY(${Math.sin(t * 2) * 4 - voice * 6}px) rotate(${Math.sin(t) * 2 + me * 9 - voice * 4}deg)`
	curves.value = waves(t, Math.max(voice, me))
})

// A fan of Bézier curves carries the sound out from either earcup.
function waves(t: number, volume: number) {
	return Array.from({ length: 11 }, (_, i) => {
		const phase = t * 1.8 + i * 0.19
		const a = (24 + volume * 64) * Math.sin(phase)
		const b = (38 + volume * 90) * Math.cos(phase)
		const spread = (i - 5) * (4 + volume * 3)
		return `M0 100 C95 ${100 + a} 140 ${100 + b + spread} 225 100 S350 ${100 - b + spread} 500 100`
	})
}
</script>
<style scoped>
.stage {
	height: clamp(116px, min(24dvh, 38vw), 220px);
}
.stage > svg {
	mask-image: linear-gradient(
		to right,
		transparent,
		#000 20%,
		#000 34%,
		transparent 46% 54%,
		#000 66%,
		#000 80%,
		transparent
	);
}
.wave {
	vector-effect: non-scaling-stroke;
	stroke-width: 1.35;
}
.bird {
	aspect-ratio: 220/204;
}
@media (max-height: 800px) {
	.stage {
		height: clamp(92px, 17dvh, 136px);
	}
}
@media (max-width: 640px) {
	.stage > svg {
		mask-image: linear-gradient(to right, #000, transparent 36% 64%, #000);
	}
}
</style>
