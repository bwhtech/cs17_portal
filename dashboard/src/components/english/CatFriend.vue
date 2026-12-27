<template>
	<svg viewBox="0 0 220 204" aria-hidden="true" fill="none" :data-mood="mood">
		<ellipse v-if="shadow" cx="110" cy="188" rx="67" ry="8" fill="#120f08" opacity=".085" />
		<path d="M59 181C63 167 91 167 94 182Q96 189 87 189H66Q55 189 59 181" fill="#c77550" />
		<g class="posture">
			<g class="breath">
				<g ref="body" class="body">
					<path
						d="M152 165C193 179 208 156 197 133C190 120 195 104 205 100"
						stroke="#ed8f49"
						stroke-width="21"
						stroke-linecap="round"
					/>
					<path
						d="M193 122Q192 107 205 100"
						stroke="#ffcf88"
						stroke-width="21"
						stroke-linecap="round"
					/>
					<path d="M192 162l15 -4M178 157l6 20" stroke="#a95739" stroke-width="8" />
					<path d="M67 118C40 118 31 153 44 159Q53 164 73 145" fill="#ed904b" />
					<path
						d="M64 106C52 130 46 154 61 172C76 189 135 191 151 174Q173 155 147 106"
						fill="#ffb365"
					/>
					<path
						d="M75 132Q93 111 117 134C136 154 121 182 99 182C76 182 61 153 75 132"
						fill="#fff1d2"
					/>
					<path d="M116 132Q140 147 133 169Q114 166 107 138" fill="#c52d68" />
					<path d="M57 110Q100 128 153 105L152 127Q108 151 59 128Z" fill="#f74080" />
					<g transform="rotate(4 100 80)">
						<path
							d="M43 69Q36 39 42 21Q45 13 54 18L83 37Q106 30 131 35L159 13Q168 6 172 18Q178 38 171 63C188 101 165 125 107 126C61 128 26 113 43 69"
							fill="#ffbc70"
						/>
						<path
							d="M119 36L131 35L159 13Q168 6 172 18Q178 38 171 63Q176 76 175 85Q147 95 128 77Q116 66 119 36"
							fill="#684054"
						/>
						<path d="M51 53L50 29L70 43ZM145 41L164 23L163 54Z" fill="#ff9388" />
						<path
							d="M85 37Q92 32 110 33Q107 77 128 84Q141 89 153 86Q163 100 152 116Q135 126 107 126Q67 128 49 111Q41 101 51 86C84 91 89 66 85 37"
							fill="#fff2d6"
						/>
						<g stroke="#78403b" stroke-width="3.5" stroke-linecap="round">
							<path d="M53 94L27 90M54 102L29 108M147 94L175 89M148 102L174 108" />
						</g>
						<g fill="#ff4385">
							<circle cx="147" cy="44" r="9" />
							<circle cx="158" cy="52" r="9" />
							<circle cx="154" cy="64" r="9" />
							<circle cx="141" cy="64" r="9" />
							<circle cx="137" cy="52" r="9" />
						</g>
						<circle cx="147" cy="55" r="6" fill="#ffdb4f" />
					</g>
					<g transform="translate(97 92) rotate(4)">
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
						<g stroke="#201922" stroke-linecap="round" stroke-width="4.5">
							<path class="grin" d="M-15 5Q-4 7 12 5" />
							<path class="smile" d="M-15 4Q-2 17 12 4" />
						</g>
						<path
							d="M-10 -5Q-10 -10 -2 -10Q7 -10 6 -5Q4 0 -2 0Q-8 -1 -10 -5"
							fill="#713345"
						/>
						<path
							d="M-42 -1h8M32 -1h9"
							stroke="#fa8a7f"
							stroke-linecap="round"
							stroke-width="7"
						/>
					</g>
					<g ref="paw" class="paw">
						<path
							d="M136 132Q149 119 164 133C183 149 181 163 170 167Q157 171 139 154Q128 142 136 132"
							fill="#ed904b"
						/>
						<path
							d="M154 165Q149 149 170 142Q186 159 171 167Q164 170 154 165"
							fill="#fff1d2"
						/>
					</g>
				</g>
			</g>
		</g>
		<path
			d="M117 181C121 166 152 168 154 183Q156 190 146 190H125Q115 190 117 181"
			fill="#ffb365"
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
