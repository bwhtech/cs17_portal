<template>
	<aside class="flex flex-col gap-3">
		<section
			v-if="shown.includes('story')"
			class="note flex min-h-0 flex-1 flex-col rounded-7 border border-outline-gray-1 bg-surface-base p-4 pb-0 sm:p-5 sm:pb-0 lg:flex-none"
		>
			<h2 class="flex shrink-0 items-center gap-2 text-lg-semibold text-ink-gray-9">
				<span
					class="lucide-book-open size-4 shrink-0 text-[color:var(--tutor)]"
					aria-hidden="true"
				/>{{ scenario.title }}
			</h2>
			<div class="cs17-scroll-fade mt-2 min-h-0 overflow-y-auto overscroll-contain pb-5">
				<StoryText
					:lines="scenario.story"
					class="text-p-md leading-relaxed text-ink-gray-8"
				/>
			</div>
		</section>
		<section
			v-if="shown.includes('transcript')"
			:aria-labelledby="transcriptId"
			class="note flex min-h-0 flex-1 flex-col rounded-7 border border-outline-gray-1 bg-surface-base p-4 pb-0 sm:p-5 sm:pb-0 lg:min-h-52"
		>
			<h2
				:id="transcriptId"
				class="flex shrink-0 items-center gap-2 text-lg-semibold text-ink-gray-9"
			>
				<span
					class="lucide-message-square-text size-4 shrink-0 text-[color:var(--tutor)]"
					aria-hidden="true"
				/>Transcript
			</h2>
			<div
				ref="scroller"
				class="cs17-scroll-fade relative min-h-0 flex-1 overflow-y-auto overscroll-contain"
			>
				<SpokenLines
					v-if="lines.length"
					ref="spoken"
					class="pb-5 pt-2"
					:lines="lines"
					:partner="scenario.scene?.role"
					:character="scenario.character"
				/>
				<p v-else class="pt-2 text-p-base text-ink-gray-6">Nothing said yet.</p>
			</div>
		</section>
	</aside>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, useId, useTemplateRef, watch } from 'vue'
import type { SpokenLine } from '@/composables/useEnglishCall'
import type { CallNote, EnglishScenario } from './english'
import SpokenLines from './SpokenLines.vue'
import StoryText from './StoryText.vue'

const props = defineProps<{ scenario: EnglishScenario; lines: SpokenLine[]; shown: CallNote[] }>()

const transcriptId = useId()
const scroller = useTemplateRef('scroller')
const spoken = useTemplateRef('spoken')

const isShown = computed(() => props.shown.includes('transcript'))
onMounted(showLatest)
watch(isShown, () => nextTick(showLatest))
watch(
	() => props.lines.length,
	async () => {
		// Somebody who has scrolled back is reading.
		const isFollowing = isAtEnd()
		await nextTick()
		if (isFollowing) showLatest()
	},
)

function isAtEnd(): boolean {
	const box = scroller.value
	return !box || box.scrollHeight - box.scrollTop - box.clientHeight < 40
}

/** The scroll area fades this much at its top, which is the room between two lines. */
const FADE = 20

/** Starts with a whole line and its speaker, so there can be some room under the last one. */
function showLatest() {
	const box = scroller.value
	const list = spoken.value?.$el as HTMLElement | undefined
	const items = Array.from(list?.children ?? []) as HTMLElement[]
	const last = items.at(-1)
	if (!box || !list || !last) return
	const end = last.offsetTop + last.offsetHeight
	const first = items.find((item) => end - item.offsetTop <= box.clientHeight - 2 * FADE) ?? last
	const room = box.clientHeight - FADE - (end - first.offsetTop)
	list.style.paddingBottom = `${Math.max(FADE, room)}px`
	box.scrollTop = first.offsetTop - FADE
}
</script>

<style scoped>
.note {
	box-shadow: 0 3px 14px color-mix(in srgb, var(--ink-gray-9) 3%, transparent);
}
</style>
