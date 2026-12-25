<template>
	<AppHeader title="Calendar">
		<template v-if="isFaculty && timetable?.slots.length" #actions>
			<TimetableActions
				:cohort="cohort"
				:quarter="quarter"
				:timetable="timetable"
				@edit-times="openTimes"
				@changed="timetableCall.reload()"
			/>
		</template>
	</AppHeader>

	<PageBody class="space-y-5">
		<div v-if="cohorts.length > 1" class="w-full max-w-xs">
			<Select
				label="Cohort"
				:model-value="cohort"
				:options="cohorts"
				@update:model-value="pickCohort(String($event))"
			/>
		</div>

		<TabButtons
			v-if="quarter"
			fluid
			class="mx-auto md:max-w-96"
			aria-label="Quarter"
			:model-value="quarter"
			:options="quarterOptions"
			@update:model-value="pickedQuarter = String($event)"
		/>

		<LoadError
			v-if="failed"
			title="Could not load the calendar"
			:loading="cohortsCall?.loading || timetableCall.loading"
			@retry="retry"
		/>

		<EmptyState
			v-else-if="isFaculty && cohortsCall?.data && !cohort"
			icon="lucide-calendar-days"
			title="No cohorts yet"
			description="A calendar belongs to a cohort."
		/>

		<Skeleton v-else-if="!timetable" class="cs17-delay-in h-96 rounded-6" />

		<EmptyState
			v-else-if="!timetable.slots.length"
			icon="lucide-calendar-days"
			:title="quarter ? `No classes for ${quarter} yet` : 'No classes yet'"
			:description="
				isFaculty
					? 'Set the class times first, then add the classes.'
					: 'Your classes show up here once your faculty add them.'
			"
		>
			<template v-if="isFaculty" #action>
				<div class="flex flex-wrap justify-center gap-2">
					<CopyQuarterButton
						v-if="timetable.copy_from?.length"
						:cohort="cohort"
						:quarter="quarter"
						:sources="timetable.copy_from"
						@copied="timetableCall.reload()"
					/>
					<Button
						variant="solid"
						theme="gray"
						label="Set class times"
						@click="openTimes"
					/>
				</div>
			</template>
		</EmptyState>

		<template v-else>
			<!-- On a phone the header has no room for a second button. -->
			<div v-if="!isDesktop && timetable.copy_from?.length" class="flex justify-center">
				<CopyQuarterButton
					:cohort="cohort"
					:quarter="quarter"
					:sources="timetable.copy_from"
					@copied="timetableCall.reload()"
				/>
			</div>
			<component
				:is="isDesktop ? TimetableWeek : TimetableDay"
				:timetable="timetable"
				:editable="isFaculty"
				@select="openCell"
			/>
		</template>

		<MonthPlan
			v-if="!failed && timetable?.months.length"
			:key="`${timetable.cohort}-${timetable.quarter}`"
			class="mx-auto max-w-[74rem]"
			:timetable="timetable"
			:editable="isFaculty"
			@edit-topics="openTopics"
			@edit-exams="openExams"
			@edit-holidays="openHolidays"
			@edit-breaks="openBreaks"
		/>
	</PageBody>

	<template v-if="isFaculty && timetable">
		<ClassTimesDialog
			:key="`times-${opened}`"
			v-model:open="timesOpen"
			:cohort="cohort"
			:quarter="quarter"
			:timetable="timetable"
			@saved="timetableCall.reload()"
		/>
		<ClassFormDialog
			v-if="cell"
			:key="`class-${opened}`"
			v-model:open="classOpen"
			:cohort="cohort"
			:quarter="quarter"
			:timetable="timetable"
			:cell="cell"
			@saved="timetableCall.reload()"
		/>
		<TopicsDialog
			v-if="month"
			:key="`topics-${opened}`"
			v-model:open="topicsOpen"
			:cohort="cohort"
			:timetable="timetable"
			:month="month"
			@saved="timetableCall.reload()"
		/>
		<BreaksDialog
			:key="`breaks-${opened}`"
			v-model:open="breaksOpen"
			:cohort="cohort"
			:timetable="timetable"
			@saved="timetableCall.reload()"
		/>
		<HolidaysDialog
			v-if="month"
			:key="`holidays-${opened}`"
			v-model:open="holidaysOpen"
			:cohort="cohort"
			:month="month"
			@saved="timetableCall.reload()"
		/>
		<ExamDatesDialog
			v-if="month"
			:key="`exams-${opened}`"
			v-model:open="examsOpen"
			:cohort="cohort"
			:quarter="quarter"
			:month="month"
			@saved="timetableCall.reload()"
		/>
	</template>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { Button, Select, Skeleton, TabButtons, useCall } from 'frappe-ui'
import EmptyState from '@/components/common/EmptyState.vue'
import LoadError from '@/components/common/LoadError.vue'
import PageBody from '@/components/common/PageBody.vue'
import AppHeader from '@/components/shell/AppHeader.vue'
import BreaksDialog from '@/components/timetable/BreaksDialog.vue'
import ClassFormDialog from '@/components/timetable/ClassFormDialog.vue'
import ClassTimesDialog from '@/components/timetable/ClassTimesDialog.vue'
import CopyQuarterButton from '@/components/timetable/CopyQuarterButton.vue'
import ExamDatesDialog from '@/components/timetable/ExamDatesDialog.vue'
import HolidaysDialog from '@/components/timetable/HolidaysDialog.vue'
import MonthPlan from '@/components/timetable/MonthPlan.vue'
import TimetableActions from '@/components/timetable/TimetableActions.vue'
import TimetableDay from '@/components/timetable/TimetableDay.vue'
import TimetableWeek from '@/components/timetable/TimetableWeek.vue'
import TopicsDialog from '@/components/timetable/TopicsDialog.vue'
import {
	QUARTERS,
	type Timetable,
	type TimetableCell,
	type TimetableMonth,
} from '@/components/timetable/timetable'
import { useBreakpoint } from '@/composables/useBreakpoint'
import { useCohorts } from '@/composables/useCohorts'
import { useLoadFailed } from '@/composables/useLoadFailed'
import { useSession } from '@/composables/useSession'

const { isDesktop } = useBreakpoint()
const { isFaculty, cohort: sessionCohort } = useSession()

// Only faculty may list cohorts; a student always gets their own.
const cohortsCall = isFaculty.value ? useCohorts() : null
const cohorts = computed(() => cohortsCall?.data ?? [])
const pickedCohort = ref('')
const cohort = computed(() => pickedCohort.value || sessionCohort.value || cohorts.value[0] || '')

/** Empty until a quarter is picked: the server then answers with the current one. */
const pickedQuarter = ref('')
const quarterOptions = QUARTERS.map((name) => ({ label: name, value: name }))

const timetableCall = isFaculty.value
	? useCall<Timetable, { cohort: string; quarter: string }>({
			url: '/api/v2/method/cs17_portal.timetable.get_timetable',
			params: () => ({ cohort: cohort.value, quarter: pickedQuarter.value }),
			immediate: Boolean(cohort.value),
			refetch: true,
		})
	: useCall<Timetable, { quarter: string }>({
			url: '/api/v2/method/cs17_portal.timetable.get_my_timetable',
			params: () => ({ quarter: pickedQuarter.value }),
			refetch: true,
		})

const quarter = computed(() => pickedQuarter.value || timetableCall.data?.quarter || '')

// While another cohort or quarter loads, `data` still holds the last one.
const timetable = computed(() => {
	const data = timetableCall.data
	if (!data || (isFaculty.value && data.cohort !== cohort.value)) return null
	return !data.quarter || data.quarter === quarter.value ? data : null
})

const cohortsFailed = useLoadFailed(cohortsCall ?? { data: null, error: null, loading: false })
const timetableFailed = computed(
	() => Boolean(timetableCall.error) && !timetableCall.loading && !timetable.value,
)
const failed = computed(() => cohortsFailed.value || timetableFailed.value)

/** Cohorts start at different times, so each opens at its own current quarter. */
function pickCohort(name: string) {
	pickedCohort.value = name
	pickedQuarter.value = ''
}

function retry() {
	if (cohortsFailed.value) cohortsCall?.reload()
	else timetableCall.reload()
}

const timesOpen = ref(false)
const classOpen = ref(false)
const topicsOpen = ref(false)
const examsOpen = ref(false)
const holidaysOpen = ref(false)
const breaksOpen = ref(false)
const month = ref<TimetableMonth | null>(null)
const cell = ref<TimetableCell | null>(null)
/** Keys the dialogs, so each opening starts with a fresh form. */
const opened = ref(0)

function openTimes() {
	opened.value++
	timesOpen.value = true
}

function openHolidays(selected: TimetableMonth) {
	opened.value++
	month.value = selected
	holidaysOpen.value = true
}

function openBreaks() {
	opened.value++
	breaksOpen.value = true
}

function openCell(selected: TimetableCell) {
	opened.value++
	cell.value = selected
	classOpen.value = true
}

function openTopics(selected: TimetableMonth) {
	opened.value++
	month.value = selected
	topicsOpen.value = true
}

function openExams(selected: TimetableMonth) {
	opened.value++
	month.value = selected
	examsOpen.value = true
}
</script>
