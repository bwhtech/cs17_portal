<template>
	<div class="grid w-full shrink-0 grid-cols-1 items-center">
		<div class="stage relative col-start-1 row-start-1" aria-hidden="true">
			<svg
				viewBox="0 0 1000 200"
				preserveAspectRatio="none"
				class="absolute inset-0 size-full"
			>
				<g
					v-for="side in [1, -1]"
					:key="side"
					class="side"
					:opacity="helping && side === -1 ? 0.18 : 1"
					:transform="side === 1 ? undefined : 'translate(1000 0) scale(-1 1)'"
				>
					<path
						v-for="(curve, i) in curves"
						:key="i"
						:d="curve"
						class="wave"
						:stroke="`var(--ink-${i % 2 ? 'teal' : color}-5)`"
						fill="none"
						:opacity="0.85 - i * 0.066"
					/>
				</g>
			</svg>
			<div ref="portrait" class="portrait relative mx-auto h-full">
				<Transition name="face">
					<component
						:is="activePartner?.avatar ?? tutor.avatar"
						:key="activePartner?.role ?? character"
						:mood="mood"
						class="absolute inset-0 size-full"
					/>
				</Transition>
				<svg
					v-if="!activePartner"
					class="absolute inset-0 size-full overflow-visible"
					viewBox="0 0 220 204"
				>
					<path
						d="M5 19q1 14 12 15Q6 35 5 49Q4 35-7 34Q4 33 5 19"
						fill="var(--ink-amber-5)"
					/>
					<path
						d="M204 45l7 -12m4 23 14 -5"
						fill="none"
						:stroke="`var(--ink-${color}-5)`"
						stroke-width="5"
						stroke-linecap="round"
					/>
					<circle cx="197" cy="170" r="4" fill="var(--ink-amber-5)" />
				</svg>
			</div>
		</div>
		<div
			v-if="partner && helping"
			class="col-start-1 row-start-1 cs17-rise ml-[calc(50%+min(23vw,8.5rem))] flex w-[min(23vw,10rem)] flex-col items-center gap-1 text-center"
		>
			<component :is="partner.avatar" mood="listening" class="w-12 opacity-90 sm:w-20" />
			<p
				class="w-full text-balance break-words text-sm-medium sm:text-md-medium"
				:style="{ color: `var(--ink-${partner.color}-7)` }"
			>
				{{ partner.role }}
			</p>
		</div>
	</div>
</template>
<script setup lang="ts">
import { computed, shallowRef, useTemplateRef } from 'vue'
import { useAnimationFrame } from '@/composables/useAnimationFrame'
import type { VoiceLevels } from '@/composables/useEnglishCall'
import { CHARACTERS, type CharacterName, type Friend, type Mood } from './characters'
import type { Scene } from './english'

const props = defineProps<{
	character: CharacterName
	/** Only in a scene. */
	partner?: Scene & Friend
	/** The tutor steps in to help, and the partner waits at the side. */
	helping: boolean
	levels: () => VoiceLevels
	mood: Mood
}>()
const tutor = computed(() => CHARACTERS[props.character])
const activePartner = computed(() => (props.helping ? undefined : props.partner))
const color = computed(() => activePartner.value?.color ?? tutor.value.color)
const portrait = useTemplateRef('portrait')
const still = window.matchMedia('(prefers-reduced-motion: reduce)')
let voice = 0
let me = 0
let last = 0
const curves = shallowRef(waves(0, 0))

useAnimationFrame((time) => {
	if (!portrait.value || time - last < 32) return
	if (still.matches) return void (portrait.value.style.transform = '')
	last = time
	const volume = props.levels()
	voice += (volume.tutor - voice) * 0.32
	me += (volume.me - me) * 0.24
	const t = time / 1000
	const style = portrait.value.style
	style.setProperty('--voice', String(Math.min(1, voice * 1.35)))
	style.transform = `translateY(${Math.sin(t * 2) * 4 - voice * 6}px) rotate(${Math.sin(t) * 2 + me * 9 - voice * 4}deg)`
	curves.value = waves(t, Math.max(voice, me))
})

// A fan of Bézier curves carries the sound out from the portrait.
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
	height: var(--portrait);
}
.stage > svg {
	mask-image: linear-gradient(
		to right,
		transparent,
		currentColor 20%,
		currentColor 34%,
		transparent 46% 54%,
		currentColor 66%,
		currentColor 80%,
		transparent
	);
}
.wave {
	vector-effect: non-scaling-stroke;
	stroke-width: 1.35;
}
.portrait {
	aspect-ratio: 220/204;
}
@media (prefers-reduced-motion: no-preference) {
	.face-enter-active,
	.face-leave-active {
		transition: opacity 180ms ease;
	}
}
.face-enter-from,
.face-leave-to {
	opacity: 0;
}
@media (max-width: 640px) {
	.stage > svg {
		mask-image: linear-gradient(to right, currentColor, transparent 36% 64%, currentColor);
	}
}
</style>
