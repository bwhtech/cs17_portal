<template>
	<AppHeader title="English" />

	<PageBody width="narrow" class="space-y-6">
		<LoadError
			v-if="failed"
			title="Could not load your English practice"
			:loading="english.loading"
			@retry="english.reload()"
		/>

		<Skeleton v-else-if="!english.data" class="cs17-delay-in h-64 w-full rounded-4" />

		<template v-else>
			<EmptyState
				v-if="english.data.state === 'not_set_up' || !english.data.scenario"
				icon="lucide-phone"
				title="English calls are not open yet"
				description="Your teacher will tell you when they start."
			/>
			<div v-else class="flex flex-col gap-6">
				<ScenarioCard
					:english="english.data"
					:scenario="english.data.scenario"
					:connecting="status === 'connecting'"
					:error="error"
					@start="start"
				/>
				<HomeworkCard
					v-if="homeworkCall"
					:key="homeworkCall.name"
					:class="{ 'order-first': english.data.state === 'done' }"
					:call-name="homeworkCall.name"
					@done="english.reload()"
				/>
				<LiveCall
					:status="status"
					:scenario="english.data.scenario"
					:lines="lines"
					:seconds="seconds"
					:max-minutes="english.data.max_minutes"
					:tutor-is-speaking="tutorIsSpeaking"
					:is-muted="isMuted"
					:is-in-scene="isInScene"
					:scene-change="sceneChange"
					:levels="levels"
					@mute="toggleMute"
					@end="hangUp"
				/>
			</div>

			<section v-if="english.data.calls.length" class="space-y-3">
				<div class="flex flex-wrap items-baseline justify-between gap-2">
					<h2 class="text-base-medium text-ink-gray-8">Your calls</h2>
					<p class="text-sm text-ink-gray-5">{{ progress }}</p>
				</div>
				<CallsTable :calls="english.data.calls" />
			</section>
		</template>
	</PageBody>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Skeleton } from 'frappe-ui'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadError from '@/components/common/LoadError.vue'
import PageBody from '@/components/common/PageBody.vue'
import CallsTable from '@/components/english/CallsTable.vue'
import HomeworkCard from '@/components/english/HomeworkCard.vue'
import LiveCall from '@/components/english/LiveCall.vue'
import ScenarioCard from '@/components/english/ScenarioCard.vue'
import { isBeingSaved, type MyEnglish } from '@/components/english/english'
import AppHeader from '@/components/shell/AppHeader.vue'
import { useEnglishCall } from '@/composables/useEnglishCall'
import { useLoadFailed } from '@/composables/useLoadFailed'
import { usePolledCall, usePolling } from '@/composables/usePolling'

const REVIEW_POLL_MS = 5000

const english = usePolledCall<MyEnglish>({
	url: '/api/v2/method/cs17_portal.english_call.get_my_english',
})
const failed = useLoadFailed(english)

const {
	status,
	tutorIsSpeaking,
	isMuted,
	lines,
	seconds,
	error,
	isInScene,
	sceneChange,
	levels,
	start,
	toggleMute,
	hangUp,
} = useEnglishCall(() => english.reload())

const isWaitingForReview = computed(() => english.data?.calls.some(isBeingSaved) ?? false)

/** Only the last one: older homework comes back in the calls themselves. */
const homeworkCall = computed(() => english.data?.calls.find((call) => call.homework_total))

const progress = computed(() => {
	const { minutes, phrases, sentences } = english.data!.progress
	return `${minutes} min spoken · ${phrases} new phrases · ${sentences} sentences practised`
})

// The page also opens and closes with the clock.
usePolling(english.reload)
usePolling(() => {
	if (isWaitingForReview.value && status.value === 'idle') english.reload()
}, REVIEW_POLL_MS)
</script>
