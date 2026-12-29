<template>
	<svg viewBox="0 0 220 204" aria-hidden="true" fill="none" :data-mood="mood">
		<ellipse v-if="shadow" cx="110" cy="188" rx="67" ry="8" fill="#120f08" opacity=".085" />
		<path d="M52 181V153H93L91 184Q90 190 83 190H61Q52 190 52 181" fill="#7368b5" />
		<g class="posture">
			<g class="breath">
				<g ref="body" class="body">
					<path d="M66 108C39 112 32 153 46 158Q57 162 73 145" fill="#7368b5" />
					<path
						d="M62 105C52 124 43 157 58 173Q105 194 155 175Q175 146 158 109"
						fill="#a598ed"
					/>
					<path d="M129 124Q152 153 138 174L121 167L115 130" fill="#7735b9" />
					<path
						d="M58 108Q105 121 160 101L162 126Q138 149 86 143Q68 141 59 128Z"
						fill="#a03adb"
					/>
					<path
						d="M61 94C1 131 -10 39 30 29Q54 22 80 50M141 49Q163 15 194 32C231 55 203 139 154 108"
						fill="#8176c9"
					/>
					<path
						d="M63 85C22 123 6 52 35 46Q55 42 67 61M155 58Q174 32 191 48C212 67 184 119 155 95"
						fill="#f7aacf"
					/>
					<circle cx="176" cy="111" r="8" fill="#ffb427" />
					<path
						d="M45 83C45 41 70 23 105 23C146 23 168 46 166 86C165 110 146 129 101 129C63 129 44 113 45 83"
						fill="#afa3ef"
					/>
					<path
						d="M75 33Q81 13 111 10Q120 9 110 20Q130 12 139 26Q143 32 135 35Q103 27 88 47Q77 51 75 33"
						fill="#8176c9"
					/>
					<path
						d="M66 57q6 -5 13 -4M118 52q8 -1 15 4"
						stroke="#534792"
						stroke-linecap="round"
						stroke-width="5"
					/>
					<path
						d="M56 92h9M136 90h10"
						stroke="#f08ebe"
						stroke-linecap="round"
						stroke-width="8"
					/>
					<g transform="translate(100 91) rotate(-2)">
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
						<g transform="translate(20 3) scale(.8)">
							<g class="mouth">
								<path d="M-16 5H13Q9 23 -2 23Q-13 23 -16 5" fill="#32162a" />
								<path d="M-10 19Q-4 14 6 19Q-2 27 -10 19" fill="#ff7592" />
							</g>
							<g stroke="#201922" stroke-linecap="round" stroke-width="4.5">
								<path class="grin" d="M-15 5Q-4 7 12 5" />
								<path class="smile" d="M-15 4Q-2 17 12 4" />
							</g>
						</g>
						<path
							d="M-17 1Q-14 -12 -1 -10Q11 -9 11 3C10 38 -14 57 -41 48C-55 44 -62 35 -63 24Q-64 16 -54 15Q-45 14 -43 21C-35 36 -20 27 -17 1"
							fill="#8c7ed4"
						/>
						<path
							d="M-17 3l11 3M-20 13l9 4"
							stroke="#6c60af"
							stroke-width="3.5"
							stroke-linecap="round"
						/>
						<ellipse cx="-54" cy="21" rx="9" ry="5" fill="#66569f" />
					</g>
					<g ref="paw" class="paw">
						<path
							d="M135 132C151 116 169 134 178 151Q187 173 166 172Q156 172 138 155Q125 142 135 132"
							fill="#8176c9"
						/>
						<path d="M148 163Q146 148 169 139" stroke="#ffbd36" stroke-width="6" />
					</g>
				</g>
			</g>
		</g>
		<path
			d="M119 179Q119 166 143 167Q159 168 159 183Q159 191 149 191H127Q119 191 119 179"
			fill="#9184d6"
		/>
		<path d="M127 191q4 -13 10 0M141 191q5 -13 10 0" fill="#d6c5fc" />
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
