<template>
	<svg viewBox="0 0 220 204" aria-hidden="true" fill="none" :data-mood="mood">
		<ellipse v-if="shadow" cx="110" cy="188" rx="67" ry="8" fill="#120f08" opacity=".085" />
		<path d="M57 181C61 168 86 166 93 183Q95 188 86 188H64Q54 188 57 181" fill="#efa026" />
		<g class="posture">
			<g class="breath">
				<g ref="body" class="body">
					<path d="M40 118Q23 143 38 161Q44 168 58 154Z" fill="#df6128" />
					<path d="M37 73C42 -8 174 -4 179 82" stroke="#5267ff" stroke-width="12" />
					<rect x="24" y="65" width="30" height="50" rx="15" fill="#3043b9" />
					<path
						d="M42 61L39 30Q38 20 48 24L76 35Q102 27 131 34L166 19Q176 15 174 28L170 58C194 97 195 151 162 175C140 191 76 189 55 169Q32 148 39 111Q30 83 42 61"
						fill="#ff9539"
					/>
					<rect x="150" y="58" width="40" height="62" rx="20" fill="#3043b9" />
					<rect x="161" y="63" width="35" height="52" rx="17" fill="#5267ff" />
					<g transform="rotate(5 90 84)">
						<path
							d="M89 62C70 41 41 55 41 82C41 109 67 120 89 104C112 124 144 110 144 82C144 52 110 41 89 62"
							fill="#fff1d2"
						/>
						<g transform="translate(89 95) scale(-1 1)">
							<g fill="none" stroke="#201922" stroke-width="6" stroke-linecap="round">
								<path class="rest" d="M-34 -14q9 10 18 0M14 -14q7 9 14 0" />
								<g class="blink">
									<g class="awake" fill="#201922" stroke="none">
										<ellipse cx="-25" cy="-15" rx="8" ry="10" />
										<ellipse cx="21" cy="-15" rx="7" ry="9" />
									</g>
									<path class="joy" d="M-34 -12q8 -20 18 -3M14 -14q6 -17 14 1" />
								</g>
							</g>
							<g class="mouth">
								<path d="M-16 5H13Q9 23 -2 23Q-13 23 -16 5" fill="#32162a" />
								<path d="M-10 19Q-4 14 6 19Q-2 27 -10 19" fill="#ff7592" />
							</g>
							<path d="M-16 5Q-3 -12 13 5Q0 9 -16 5" fill="#ffb521" />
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
							d="M134 121C153 110 175 122 182 144L189 163C193 175 152 173 134 153Q119 135 134 121"
							fill="#df6128"
						/>
					</g>
				</g>
			</g>
		</g>
		<path
			d="M99 183C103 168 130 167 137 182Q141 190 131 190H107Q97 190 99 183"
			fill="#ffbf35"
		/>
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
	transform-origin: 147px 137px;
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
	transform: rotate(-3deg) scaleY(0.95);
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
		animation: breathe 4.1s ease-in-out infinite;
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
		animation: blink 8.6s linear infinite;
	}
	[data-mood='listening'] .body {
		animation: attend 10s ease-in-out 260ms infinite;
	}
	[data-mood='talking'] .body {
		animation: nod 3.8s ease-in-out 260ms infinite;
	}
	[data-mood='talking'] .wing {
		animation: gesture 6.6s ease-in-out 260ms infinite;
	}
	[data-mood='happy'] .wing {
		animation: wave 1.45s ease-in-out 260ms;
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
		transform: rotate(2.6deg);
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
		transform: rotate(-1.6deg) scaleY(0.978);
	}
	44% {
		transform: rotate(1deg) scaleY(0.99);
	}
	69% {
		transform: rotate(-1.2deg) scaleY(0.982);
	}
	77% {
		transform: rotate(-0.5deg) scaleY(0.995);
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
		transform: translateX(6px) rotate(-32deg);
	}
	28% {
		transform: translateX(4px) rotate(-24deg);
	}
	31% {
		transform: translateX(5px) rotate(-27deg);
	}
}
@keyframes wave {
	0%,
	100% {
		transform: rotate(0);
	}
	33% {
		transform: translateX(15px) rotate(-78deg);
	}
	50% {
		transform: translateX(11px) rotate(-51deg);
	}
	67% {
		transform: translateX(15px) rotate(-73deg);
	}
}
</style>
