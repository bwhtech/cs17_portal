<template>
	<AppHeader title="English" />

	<PageBody width="reading" class="space-y-6">
		<LoadError
			v-if="failed"
			title="Could not load your English practice"
			:loading="english.loading"
			@retry="english.reload()"
		/>

		<ScenarioSkeleton v-else-if="!english.data" class="cs17-delay-in" />

		<template v-else>
			<EmptyState
				v-if="english.data.state === 'not_set_up' || !english.data.scenario"
				icon="lucide-phone"
				title="English calls are not open yet"
				description="Your teacher will tell you when they start."
			/>
			<template v-else>
				<!-- Without a Call button, the first question is why. -->
				<CallInvite
					v-if="!isOpen"
					class="cs17-rise rounded-7 border border-outline-gray-1"
					:english="english.data"
					:scenario="english.data.scenario"
					:is-review-coming="isWaitingForReview"
				/>
				<TransitionGroup tag="div" move-class="card-move" class="space-y-6">
					<template v-for="card in cards" :key="card">
						<ScenarioCard
							v-if="card === 'story'"
							:english="english.data"
							:scenario="english.data.scenario"
							:connecting="status !== 'idle'"
							:error="error"
							@start="start"
						/>
						<HomeworkCard
							v-else
							:call-name="card"
							:story="homeworkStory"
							:quiet="isOpen || isWaitingForReview"
							@done="english.reload()"
						/>
					</template>
				</TransitionGroup>
			</template>
			<LiveCall
				v-if="english.data.scenario"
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
				@cancel="cancel"
			/>

			<section v-if="english.data.calls.length" class="space-y-3">
				<div class="flex flex-wrap items-baseline justify-between gap-2">
					<h2 class="text-lg-semibold text-ink-gray-9">Your calls</h2>
					<p class="text-sm tabular-nums text-ink-gray-6">{{ progress }}</p>
				</div>
				<CallsTable :calls="english.data.calls" />
			</section>
		</template>
	</PageBody>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadError from '@/components/common/LoadError.vue'
import PageBody from '@/components/common/PageBody.vue'
import CallInvite from '@/components/english/CallInvite.vue'
import CallsTable from '@/components/english/CallsTable.vue'
import HomeworkCard from '@/components/english/HomeworkCard.vue'
import LiveCall from '@/components/english/LiveCall.vue'
import ScenarioCard from '@/components/english/ScenarioCard.vue'
import ScenarioSkeleton from '@/components/english/ScenarioSkeleton.vue'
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
	cancel,
} = useEnglishCall(
	() => english.data?.scenario?.character ?? 'The tutor',
	() => english.reload(),
)

const isOpen = computed(() => english.data?.state === 'open')
const isNewestBeingSaved = computed(() => english.data?.calls.slice(0, 1).some(isBeingSaved))
/** Of today's call. An older one that got stuck says so only in its own row. */
const isWaitingForReview = computed(
	() => english.data?.state === 'done' && Boolean(isNewestBeingSaved.value),
)

/** Only the last one: older homework comes back in the calls themselves. */
const homeworkCall = computed(() => english.data?.calls.find((call) => call.homework_total))

/** Named only when it is not today's, or the student looks for it in today's story. */
const homeworkStory = computed(() => {
	const story = homeworkCall.value?.scenario
	return story === english.data?.scenario?.title ? undefined : story
})

/** What to do next comes first. The old homework waits while today's review is on its way. */
const cards = computed(() => {
	if (!homeworkCall.value) return ['story']
	const inOrder = ['story', homeworkCall.value.name]
	return isOpen.value || isWaitingForReview.value ? inOrder : inOrder.reverse()
})

const progress = computed(() => {
	const { minutes, phrases, sentences } = english.data!.progress
	return `${minutes} min spoken · ${phrases} new phrases · ${sentences} sentences practised`
})

// The page also opens and closes with the clock.
usePolling(english.reload)
usePolling(() => {
	if (isNewestBeingSaved.value && status.value === 'idle') english.reload()
}, REVIEW_POLL_MS)
</script>

<style scoped>
@media (prefers-reduced-motion: no-preference) {
	.card-move {
		transition: transform 260ms cubic-bezier(0.77, 0, 0.175, 1);
	}
}
</style>
