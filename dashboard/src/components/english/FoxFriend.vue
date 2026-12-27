<template>
	<svg viewBox="0 0 220 204" aria-hidden="true" fill="none" :data-mood="mood">
		<ellipse v-if="shadow" cx="110" cy="188" rx="67" ry="8" fill="#120f08" opacity=".085" />
		<path d="M58 181Q62 166 90 173Q101 189 87 189H65Q54 189 58 181" fill="#452938" />
		<g class="posture">
			<g class="breath">
				<g ref="body" class="body">
					<path
						d="M113 167C161 170 183 148 176 99Q172 82 181 85C232 104 225 180 156 180Z"
						fill="#ff9541"
					/>
					<path
						d="M177 117Q178 108 176 99Q172 82 181 85C204 94 211 115 214 127L194 116L191 126Z"
						fill="#fff0cb"
					/>
					<path d="M66 110C43 111 22 147 36 156Q47 165 72 144Z" fill="#bd4124" />
					<path
						d="M69 104C45 128 45 157 60 173C78 191 137 190 151 172Q169 149 141 104Z"
						fill="#ff7a30"
					/>
					<path d="M76 121Q89 134 120 122Q131 150 99 176Q70 155 76 121" fill="#ffefcb" />
					<path d="M115 120L158 132Q156 151 140 155Z" fill="#168449" />
					<path
						d="M54 104L149 101L152 123Q135 142 91 147Q65 137 57 124Z"
						fill="#29bf74"
					/>
					<g transform="rotate(-4 100 78)">
						<path
							d="M45 71Q33 41 36 15Q37 4 47 10Q75 22 87 39Q109 34 130 39Q149 18 174 12Q184 8 182 21Q180 56 166 76L180 86L100 124L32 86Z"
							fill="#ff7a30"
						/>
						<path
							d="M39 47Q35 31 36 15Q37 4 47 10Q62 16 73 26Q47 26 39 47M146 25Q161 15 174 12Q184 8 182 21Q181 38 176 53Q172 29 146 25"
							fill="#573042"
						/>
						<path d="M53 60L48 29L74 44ZM145 45L169 30L160 62Z" fill="#d34932" />
						<path d="M86 46Q92 29 120 21L115 32Q129 28 139 31L127 44" fill="#ff7a30" />
						<path
							d="M30 86Q54 74 75 88Q90 95 100 94Q113 95 124 88Q157 69 183 86Q192 92 179 101Q148 125 101 131Q54 122 29 99Q21 91 30 86"
							fill="#fff1d2"
						/>
						<path
							d="M66 59l11 -2M119 57l11 3"
							stroke="#973924"
							stroke-width="5"
							stroke-linecap="round"
						/>
					</g>
					<g transform="translate(100 94) rotate(-4)">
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
							d="M-14 -7C-15 -14 11 -14 10 -7Q9 0 -2 2Q-12 1 -14 -7"
							fill="#30202a"
						/>
					</g>
					<g ref="paw" class="paw">
						<path
							d="M134 130Q146 116 163 133C182 152 181 167 165 167Q158 167 140 153Q125 141 134 130"
							fill="#e45024"
						/>
						<path d="M146 158Q148 145 169 141C186 159 176 181 146 158" fill="#573042" />
					</g>
				</g>
			</g>
		</g>
		<path
			d="M115 183C119 166 149 167 153 183Q155 190 145 190H123Q112 190 115 183"
			fill="#573042"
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
