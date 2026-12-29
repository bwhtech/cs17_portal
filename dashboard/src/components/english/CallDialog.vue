<template>
	<Dialog v-model:open="open" :title="row.scenario" size="2xl">
		<p class="-mt-3 border-b border-outline-gray-1 pb-3 text-p-sm tabular-nums text-ink-gray-6">
			{{ facts }}
		</p>
		<!-- What stands above stays in view while the review scrolls. -->
		<div
			class="cs17-scroll-fade -mx-4 h-[min(44rem,calc(100dvh-11.5rem))] overflow-y-auto overscroll-contain px-4 pb-4 pt-5 sm:-mx-6 sm:px-6 sm:pb-6"
			:style="tutorColor(CHARACTERS[call.data?.character ?? 'Maya'].color)"
		>
			<LoadError
				v-if="failed"
				class="h-full !py-0"
				title="Could not load this call"
				:loading="call.loading"
				@retry="call.reload()"
			/>
			<CallReviewSkeleton v-else-if="!call.data" class="cs17-delay-in" />
			<EmptyState
				v-else-if="isEmpty"
				class="h-full !py-0"
				icon="lucide-phone"
				title="There is nothing to review for this call"
			/>
			<div v-else class="cs17-rise space-y-7">
				<div
					v-if="call.data.concern"
					class="flex gap-3 rounded-4 border border-outline-red-2 bg-surface-red-2 p-4"
					role="alert"
				>
					<span
						class="lucide-triangle-alert mt-0.5 size-4.5 shrink-0 text-ink-red-7"
						aria-hidden="true"
					/>
					<div>
						<p class="text-lg-medium text-ink-red-7">Talk to this student today</p>
						<p class="mt-1 text-p-base text-ink-gray-8">{{ call.data.concern }}</p>
					</div>
				</div>

				<AudioPlayer
					v-if="call.data.has_recording"
					:src="recordingUrl(row.name)"
					label="Recording of the call"
					:color="CHARACTERS[call.data.character].color"
				/>

				<ReviewSection v-if="call.data.praise" title="Went well" icon="lucide-thumbs-up">
					<p class="text-p-base text-ink-gray-8">{{ call.data.praise }}</p>
				</ReviewSection>

				<ReviewSection
					v-if="call.data.corrections.length"
					title="Try it this way"
					icon="lucide-lightbulb"
				>
					<ul class="space-y-3">
						<li
							v-for="correction in call.data.corrections"
							:key="correction.said"
							class="rounded-4 bg-surface-gray-1 p-4"
						>
							<p class="text-p-sm text-ink-gray-6">{{ studentName }} said</p>
							<p class="text-p-base text-ink-gray-7">{{ correction.said }}</p>
							<p class="mt-2 flex gap-2 text-p-lg-medium text-ink-gray-9">
								<span
									class="lucide-arrow-right mt-1 size-4.5 shrink-0 text-[color:var(--tutor)]"
									role="img"
									aria-label="Better:"
								/>
								<span class="min-w-0">{{ correction.better }}</span>
							</p>
							<p class="mt-2 text-p-sm text-ink-gray-7">{{ correction.why }}</p>
						</li>
					</ul>
				</ReviewSection>

				<ReviewSection
					v-if="call.data.words.length"
					title="Words to keep"
					icon="lucide-bookmark"
				>
					<WordChips :words="words" />
				</ReviewSection>

				<ReviewSection
					v-if="call.data.homework.length"
					title="Homework"
					icon="lucide-notebook-pen"
				>
					<HomeworkAnswers
						:call-name="row.name"
						:lines="call.data.homework"
						:student-name="studentName"
					/>
				</ReviewSection>

				<ReviewSection
					v-if="lines.length"
					title="Transcript"
					icon="lucide-message-square-text"
				>
					<template #action>
						<Button
							class="min-h-11 sm:min-h-8"
							size="md"
							:label="isTranscriptOpen ? 'Hide' : `Show all ${lines.length} lines`"
							:aria-expanded="isTranscriptOpen"
							:aria-controls="transcriptId"
							@click="isTranscriptOpen = !isTranscriptOpen"
						/>
					</template>
					<div v-show="isTranscriptOpen" :id="transcriptId" class="cs17-rise">
						<p class="mb-4 text-p-sm text-ink-gray-6">
							A computer wrote this down, so some words may be wrong.
						</p>
						<SpokenLines
							:lines="lines"
							:character="call.data.character"
							:partner="call.data.partner"
							:student-label="studentName"
						/>
					</div>
				</ReviewSection>
			</div>
		</div>
	</Dialog>
</template>

<script setup lang="ts">
import { computed, ref, useId, watch } from 'vue'
import { Button, Dialog, useCall } from 'frappe-ui'
import type { SpokenLine } from '@/composables/useEnglishCall'
import { useLoadFailed } from '@/composables/useLoadFailed'
import { formatDateTime } from '@/lib/dates'
import { CHARACTERS, tutorColor } from './characters'
import { clock, recordingUrl, type EnglishCallDetail, type EnglishCallRow } from './english'
import AudioPlayer from '@/components/common/AudioPlayer.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadError from '@/components/common/LoadError.vue'
import CallReviewSkeleton from './CallReviewSkeleton.vue'
import HomeworkAnswers from './HomeworkAnswers.vue'
import ReviewSection from './ReviewSection.vue'
import SpokenLines from './SpokenLines.vue'
import WordChips from './WordChips.vue'

const props = withDefaults(defineProps<{ row: EnglishCallRow; studentName?: string }>(), {
	studentName: 'You',
})
const open = defineModel<boolean>('open', { required: true })

const call = useCall<EnglishCallDetail, { call: string }>({
	url: '/api/v2/method/cs17_portal.english_call.get_call',
	params: () => ({ call: props.row.name }),
	refetch: true,
})
const failed = useLoadFailed(call)

const isTranscriptOpen = ref(false)
const transcriptId = useId()
watch(open, () => (isTranscriptOpen.value = false))

const facts = computed(() => {
	const { started_at, duration, level } = props.row
	return [formatDateTime(started_at), duration && clock(duration), `Level ${level}`]
		.filter(Boolean)
		.join(' · ')
})

const words = computed(() => call.data!.words.map(({ word, meaning }) => ({ text: word, meaning })))

const lines = computed<SpokenLine[]>(() =>
	(call.data?.transcript ?? []).map((turn, id) => ({
		id,
		who: turn.role === 'user' ? 'me' : turn.is_partner ? 'partner' : 'tutor',
		text: turn.text,
	})),
)

/** Nobody spoke, and there is no recording. */
const isEmpty = computed(() => {
	const { concern, has_recording, praise, transcript, homework } = call.data!
	return !concern && !has_recording && !praise && !transcript.length && !homework.length
})
</script>
