<template>
	<svg viewBox="0 0 220 204" aria-hidden="true" fill="none" :data-mood="mood">
		<ellipse v-if="shadow" cx="110" cy="188" rx="67" ry="8" fill="#120f08" opacity=".085" />
		<path
			d="M121 183Q123 169 143 172C161 173 166 188 155 188H128Q119 188 121 183"
			fill="#efa026"
		/>
		<g class="posture">
			<g class="breath">
				<g ref="body" class="body">
					<path
						d="M92 137C59 152 33 151 15 147C5 145 5 154 14 162Q32 179 78 179Z"
						fill="#16af88"
					/>
					<path
						d="M86 132Q52 146 20 135C7 131 10 143 21 151Q44 168 85 164Z"
						fill="#52dfae"
					/>
					<path d="M157 111C175 121 179 154 168 161Q158 165 149 146Z" fill="#16af88" />
					<g transform="rotate(-8 123 82)">
						<path d="M59 83C57 -8 174 -6 181 72" stroke="#f32b82" stroke-width="12" />
						<rect x="166" y="64" width="27" height="49" rx="13" fill="#bf1964" />
					</g>
					<path
						d="M62 84C64 50 89 26 124 26C167 26 189 56 184 91Q182 109 160 123C170 157 150 185 112 185C78 185 48 170 55 138Q61 112 62 84"
						fill="#52dfae"
					/>
					<g transform="rotate(-8 123 82)">
						<rect x="47" y="56" width="39" height="61" rx="19" fill="#bf1964" />
						<rect x="41" y="61" width="34" height="51" rx="17" fill="#f32b82" />
						<g transform="translate(143 89)">
							<g fill="none" stroke="#201922" stroke-width="6" stroke-linecap="round">
								<path class="rest" d="M-39 -14q9 10 18 0M11 -14q7 9 14 0" />
								<g class="blink">
									<g class="awake" fill="#201922" stroke="none">
										<ellipse cx="-29" cy="-15" rx="6" ry="9" />
										<ellipse cx="18" cy="-15" rx="5.5" ry="8.5" />
									</g>
									<path class="joy" d="M-39 -12q8 -20 18 -3M11 -14q6 -17 14 1" />
								</g>
							</g>
							<g class="mouth">
								<path d="M-16 5H13Q9 23 -2 23Q-13 23 -16 5" fill="#32162a" />
								<path d="M-10 19Q-4 14 6 19Q-2 27 -10 19" fill="#ff7592" />
							</g>
							<path
								d="M-16 5Q-4 -9 10 -2Q19 2 17 14Q9 6 -1 7Q-12 9 -16 5"
								fill="#ffb521"
							/>
							<path
								class="grin"
								d="M-17 4Q-9 10 12 5"
								stroke="#201922"
								stroke-width="4"
								stroke-linecap="round"
							/>
							<g class="smile">
								<path d="M-16 4Q-2 17 12 4" fill="#ffb521" />
								<path
									d="M-16 4Q-2 17 12 4"
									stroke="#201922"
									stroke-width="4.5"
									stroke-linecap="round"
								/>
							</g>
						</g>
					</g>
					<g ref="wing" class="wing">
						<path
							d="M102 129C91 111 64 118 51 142Q45 153 38 160C32 167 57 173 77 165Q109 153 102 129"
							fill="#16af88"
						/>
					</g>
				</g>
			</g>
		</g>
		<path d="M89 183C90 169 116 166 124 181Q128 190 116 190H96Q88 190 89 183" fill="#ffbf35" />
	</svg>
</template>
<script setup lang="ts">
import { nextTick, ref, watch } from 'vue'
import type { Mood } from './characters'

const props = withDefaults(
	defineProps<{
		mood?: Mood
		shadow?: boolean
	}>(),
	{ mood: 'happy' },
)

const body = ref<SVGGElement>()
const wing = ref<SVGGElement>()

// Let a gesture interrupted mid-stroke settle before the next keyframes start.
watch(
	() => props.mood,
	async () => {
		const parts = [body.value, wing.value]
		for (const part of parts) {
			if (part) part.style.transform = getComputedStyle(part).transform
		}
		await nextTick()
		body.value?.getBoundingClientRect()
		for (const part of parts) {
			if (part) part.style.removeProperty('transform')
		}
	},
)
</script>
<style scoped>
.posture,
.breath,
.body {
	transform-origin: 110px 183px;
}
.wing {
	transform-origin: 82px 137px;
}
.blink {
	transform-origin: 0 -15px;
}
.mouth {
	transform-origin: 0 5px;
	transform: scaleY(0);
}
.rest,
.joy,
.grin {
	opacity: 0;
}
[data-mood='asleep'] .posture {
	transform: rotate(3deg) scaleY(0.95);
}
[data-mood='asleep'] .rest,
[data-mood='happy'] .joy,
[data-mood='happy'] .grin,
[data-mood='asleep'] .grin {
	opacity: 1;
}
[data-mood='asleep'] .awake,
[data-mood='happy'] .awake,
[data-mood='happy'] .smile,
[data-mood='asleep'] .smile {
	opacity: 0;
}
[data-mood='happy'] .mouth {
	transform: scaleY(1);
}
[data-mood='talking'] .mouth {
	transform: scaleY(0.65);
}

@media (prefers-reduced-motion: no-preference) {
	.posture,
	.body,
	.wing {
		transition: transform 240ms cubic-bezier(0.23, 1, 0.32, 1);
	}
	.breath {
		animation: breathe 3.2s ease-in-out infinite;
	}
	.rest,
	.joy,
	.awake,
	.smile,
	.grin {
		transition: opacity 160ms ease;
	}
	.mouth {
		transition: transform 180ms ease;
	}
	[data-mood='talking'] .mouth {
		transform: scaleY(clamp(0, var(--voice, 0), 1));
		transition-duration: 55ms;
		transition-timing-function: linear;
	}
	.blink {
		animation: blink 7.4s linear infinite;
	}
	[data-mood='listening'] .body {
		animation: attend 8s ease-in-out 260ms infinite;
	}
	[data-mood='talking'] .body {
		animation: nod 2.9s ease-in-out 260ms infinite;
	}
	[data-mood='talking'] .wing {
		animation: gesture 5.2s ease-in-out 260ms infinite;
	}
	[data-mood='happy'] .wing {
		animation: wave 1.1s ease-in-out 260ms;
	}
}
@keyframes breathe {
	0%,
	100% {
		transform: scaleY(1);
	}
	46% {
		transform: scaleY(1.015);
	}
}
@keyframes blink {
	0%,
	28%,
	31%,
	78%,
	81%,
	100% {
		transform: scaleY(1);
	}
	29.4%,
	79.4% {
		transform: scaleY(0.12);
	}
}
@keyframes attend {
	0%,
	12%,
	39%,
	100% {
		transform: rotate(0);
	}
	21%,
	29% {
		transform: rotate(-2.6deg);
	}
}
@keyframes nod {
	0%,
	28%,
	56%,
	88%,
	100% {
		transform: rotate(0);
	}
	12% {
		transform: rotate(1.6deg) scaleY(0.978);
	}
	44% {
		transform: rotate(-1deg) scaleY(0.99);
	}
	69% {
		transform: rotate(1.2deg) scaleY(0.982);
	}
	77% {
		transform: rotate(0.5deg) scaleY(0.995);
	}
}
@keyframes gesture {
	0%,
	13%,
	39%,
	100% {
		transform: rotate(0);
	}
	23% {
		transform: translateX(-6px) rotate(32deg);
	}
	28% {
		transform: translateX(-4px) rotate(24deg);
	}
	31% {
		transform: translateX(-5px) rotate(27deg);
	}
}
@keyframes wave {
	0%,
	100% {
		transform: rotate(0);
	}
	33% {
		transform: translateX(-15px) rotate(78deg);
	}
	50% {
		transform: translateX(-11px) rotate(51deg);
	}
	67% {
		transform: translateX(-15px) rotate(73deg);
	}
}
</style>
