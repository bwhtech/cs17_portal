<template>
	<svg viewBox="0 0 220 204" aria-hidden="true" fill="none" :data-mood="mood">
		<ellipse v-if="shadow" cx="110" cy="188" rx="67" ry="8" fill="#120f08" opacity=".085" />
		<path d="M54 181C57 164 93 164 95 183Q96 190 86 190H63Q51 190 54 181" fill="#84442e" />
		<g class="posture">
			<g class="breath">
				<g ref="body" class="body">
					<path d="M59 112C32 114 19 152 33 161Q43 168 65 146" fill="#92472d" />
					<path
						d="M57 100C43 122 39 154 53 171C70 191 147 191 164 171Q181 150 161 108Z"
						fill="#3976e7"
					/>
					<path d="M97 130V181" stroke="#2357bb" stroke-width="4" />
					<circle cx="105" cy="158" r="3" fill="#c6ecff" />
					<path
						d="M56 113L138 117L120 148Q116 154 110 149L97 136L84 148Q79 152 76 147Z"
						fill="#8acbff"
					/>
					<g fill="#a64d2a">
						<circle cx="58" cy="43" r="28" />
						<circle cx="160" cy="40" r="30" />
					</g>
					<g fill="#6c342b">
						<circle cx="58" cy="43" r="16" />
						<circle cx="160" cy="40" r="17" />
					</g>
					<path
						d="M37 78C40 41 65 22 107 22C156 22 177 48 180 85C184 121 152 136 101 134C57 134 32 119 37 78"
						fill="#c97641"
					/>
					<g transform="rotate(-3 98 86)">
						<path
							d="M61 49q6 -5 14 -3M117 45q9 -3 16 3"
							stroke="#693023"
							stroke-linecap="round"
							stroke-width="5"
						/>
						<path
							d="M40 68L51 70M91 71Q97 67 104 71M149 69L172 62"
							stroke="#202643"
							stroke-width="6"
							stroke-linecap="round"
						/>
						<g fill="#ffd799" stroke="#202643" stroke-width="5.5">
							<rect x="49" y="55" width="43" height="37" rx="15" />
							<rect x="104" y="55" width="46" height="38" rx="16" />
						</g>
						<path
							d="M63 104C63 91 78 82 96 82C117 82 134 92 134 107C134 124 117 130 98 130C77 130 63 120 63 104"
							fill="#ffe2b5"
						/>
					</g>
					<g transform="translate(100 94) rotate(-3)">
						<g
							transform="translate(0 -5)"
							fill="none"
							stroke="#201922"
							stroke-width="6"
							stroke-linecap="round"
						>
							<path class="rest" d="M-38 -14q9 10 18 0M19 -14q8 9 16 0" />
							<g class="blink">
								<g class="awake" fill="#201922" stroke="none">
									<ellipse cx="-29" cy="-15" rx="8" ry="10" />
									<ellipse cx="27" cy="-15" rx="7" ry="9" />
								</g>
								<path class="joy" d="M-38 -12q8 -20 18 -3M19 -14q7 -17 16 1" />
							</g>
						</g>
						<g class="mouth">
							<path d="M-16 5H13Q9 23 -2 23Q-13 23 -16 5" fill="#32162a" />
							<path d="M-10 19Q-4 14 6 19Q-2 27 -10 19" fill="#ff7592" />
						</g>
						<g stroke="#201922" stroke-linecap="round" stroke-width="4.5">
							<path class="grin" d="M-15 5Q-4 7 12 5" />
							<path class="smile" d="M-15 4Q-2 17 12 4" />
						</g>
						<path
							d="M-15 -4Q-18 -12 -3 -12Q14 -13 12 -5Q10 1 -2 2Q-12 1 -15 -4"
							fill="#35202a"
						/>
					</g>
					<g ref="paw" class="paw">
						<path
							d="M132 131C140 118 157 119 170 128C193 144 197 164 184 169Q166 176 142 154Q126 143 132 131"
							fill="#a95430"
						/>
						<path
							d="M127 144Q124 129 138 122Q158 114 174 133Q158 139 150 160Q133 155 127 144"
							fill="#265dca"
						/>
					</g>
				</g>
			</g>
		</g>
		<path
			d="M117 182C120 166 157 166 160 183Q161 191 152 191H125Q114 191 117 182"
			fill="#a95430"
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
const paw = ref<SVGGElement>()

// Let a gesture interrupted mid-stroke settle before the next keyframes start.
watch(
	() => props.mood,
	async () => {
		const parts = [body.value, paw.value]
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
<style scoped src="./friend.css"></style>
