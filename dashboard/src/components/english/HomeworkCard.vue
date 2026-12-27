<template>
	<section
		ref="card"
		:style="call.data && tutorColor(CHARACTERS[call.data.character].color)"
		class="scroll-mt-16 space-y-5 rounded-7 border border-outline-gray-1 bg-surface-base p-5 sm:p-7"
		:aria-busy="!call.data && !failed"
	>
		<div class="flex items-start justify-between gap-3">
			<div class="min-w-0">
				<h2 class="flex items-center gap-2 text-lg-semibold text-ink-gray-9">
					<span
						class="lucide-notebook-pen size-5 shrink-0 text-[color:var(--tutor,var(--ink-gray-6))]"
						aria-hidden="true"
					/>Your homework
				</h2>
				<p v-if="story" class="mt-1 text-p-sm text-ink-gray-6">From “{{ story }}”</p>
			</div>
			<p v-if="lines.length" class="shrink-0 pt-0.5 text-sm tabular-nums text-ink-gray-6">
				<template v-if="current">Step {{ position + 1 }} of {{ lines.length }}</template>
				<template v-else>{{ doneCount }} of {{ lines.length }} done</template>
			</p>
		</div>

		<LoadError
			v-if="failed"
			class="!py-4"
			title="Could not load your homework"
			:loading="call.loading"
			@retry="call.reload()"
		/>
		<HomeworkSkeleton v-else-if="!call.data" class="cs17-delay-in" />
		<template v-else>
			<div class="flex gap-1" aria-hidden="true">
				<div
					v-for="line in lines"
					:key="line.name"
					class="h-1 flex-1 rounded-full transition duration-200 motion-reduce:transition-none"
					:class="[
						line.is_done
							? 'bg-surface-teal-6'
							: line === current
								? 'bg-[color:var(--tutor)]'
								: 'bg-surface-gray-3',
						line === current && 'scale-y-[1.75]',
					]"
				/>
			</div>
			<!-- Takes the keyboard to the new step. -->
			<div ref="step" tabindex="-1" class="outline-none focus-visible:!shadow-none">
				<div v-if="current" :key="current.name" class="cs17-rise space-y-5">
					<component
						:is="current.kind === 'Say' ? SayLine : WriteLine"
						:call-name="callName"
						:character="call.data.character"
						:line="current"
						:quiet="quiet"
						@answered="save"
					>
						<template #next>
							<Button
								class="cs17-rise min-h-11 w-full sm:w-auto sm:min-w-32"
								size="lg"
								:variant="quiet ? 'subtle' : 'solid'"
								:label="position === lines.length - 1 ? 'Finish' : 'Next'"
								icon-right="lucide-arrow-right"
								@click="go(position + 1)"
							/>
						</template>
					</component>
					<div v-if="position > 0" class="border-t border-outline-gray-1 pt-3">
						<Button
							class="-ml-2 min-h-11 sm:min-h-8"
							size="md"
							variant="ghost"
							icon-left="lucide-arrow-left"
							label="Back"
							@click="go(position - 1)"
						/>
					</div>
				</div>
				<div v-else class="cs17-rise flex flex-wrap items-center gap-4">
					<component
						:is="CHARACTERS[call.data.character].avatar"
						mood="happy"
						shadow
						class="w-14 shrink-0"
					/>
					<div class="min-w-0 flex-1 basis-48">
						<p class="text-lg-medium text-ink-gray-9">All done. Great work!</p>
						<p class="mt-1 text-p-base text-ink-gray-7">
							{{ call.data.character }} will practise these sentences with you in your
							next call.
						</p>
					</div>
					<Button
						class="min-h-11 w-full sm:min-h-8 sm:w-auto"
						size="md"
						label="Practise again"
						icon-left="lucide-rotate-ccw"
						@click="go(0)"
					/>
				</div>
			</div>
		</template>
	</section>
</template>

<script setup lang="ts">
import { computed, nextTick, ref, useTemplateRef, watch } from 'vue'
import { Button, useCall } from 'frappe-ui'
import LoadError from '@/components/common/LoadError.vue'
import { useLoadFailed } from '@/composables/useLoadFailed'
import { usePolling } from '@/composables/usePolling'
import { bringIntoView } from '@/lib/scroll'
import { CHARACTERS, tutorColor } from './characters'
import type { EnglishCallDetail, HomeworkLine } from './english'
import HomeworkSkeleton from './HomeworkSkeleton.vue'
import SayLine from './SayLine.vue'
import WriteLine from './WriteLine.vue'

const AUDIO_POLL_MS = 4000
const APP_HEADER_PX = 64

const props = defineProps<{
	callName: string
	/** The story it comes from, when that is not today's. */
	story?: string
	/** Something else on the page is the main thing to do now. */
	quiet?: boolean
}>()
const emit = defineEmits<{ done: [] }>()

const call = useCall<EnglishCallDetail, { call: string }>({
	url: '/api/v2/method/cs17_portal.english_call.get_call',
	params: () => ({ call: props.callName }),
})
const failed = useLoadFailed(call)

const lines = ref<HomeworkLine[]>([])
const position = ref(0)
const current = computed<HomeworkLine | undefined>(() => lines.value[position.value])
const doneCount = computed(() => lines.value.filter((line) => line.is_done).length)

watch(
	() => call.data,
	(data, previous) => {
		if (!data) return
		lines.value = data.homework
		if (previous) return
		const next = lines.value.findIndex((line) => !line.is_done)
		position.value = next === -1 ? lines.value.length : next
	},
	{ immediate: true },
)

const card = useTemplateRef('card')
const step = useTemplateRef('step')

/** A step can be much shorter than the last one, and then its top is off the screen. */
async function go(to: number) {
	position.value = to
	await nextTick()
	step.value?.focus({ preventScroll: true })
	if (card.value!.getBoundingClientRect().top < APP_HEADER_PX) bringIntoView(card.value, 'start')
}

// The tutor's voice for the sentences is made just after the homework itself.
usePolling(() => {
	if (lines.value.some((line) => line.kind === 'Say' && !line.has_audio)) call.reload()
}, AUDIO_POLL_MS)

function save(answered: HomeworkLine) {
	lines.value = lines.value.map((line) => (line.name === answered.name ? answered : line))
	if (answered.is_done) emit('done')
}
</script>
