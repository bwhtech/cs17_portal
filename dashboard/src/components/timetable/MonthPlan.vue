<!-- The months of one quarter: what is taught, and when the exams and holidays are. -->
<template>
	<div class="space-y-4">
		<div class="flex items-center gap-2 md:grid md:grid-cols-[1fr_20rem_1fr]">
			<TabButtons
				v-model="picked"
				fluid
				class="min-w-0 flex-1 md:col-start-2"
				aria-label="Month"
				:options="options"
			/>
			<Button
				v-if="editable"
				class="md:justify-self-end"
				icon-left="lucide-calendar-off"
				label="Breaks"
				@click="emit('editBreaks')"
			/>
		</div>
		<div class="grid gap-4 lg:grid-cols-3">
			<MonthTopics
				:timetable="timetable"
				:month="month"
				:editable="editable && timetable.slots.length > 0"
				@edit="emit('editTopics', month)"
			/>
			<ExamDates
				:timetable="timetable"
				:month="month"
				:editable="editable"
				@edit="emit('editExams', month)"
			/>
			<MonthHolidays
				:month="month"
				:editable="editable"
				@edit="emit('editHolidays', month)"
			/>
		</div>
	</div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { Button, TabButtons } from 'frappe-ui'
import ExamDates from '@/components/timetable/ExamDates.vue'
import MonthHolidays from '@/components/timetable/MonthHolidays.vue'
import MonthTopics from '@/components/timetable/MonthTopics.vue'
import { type Timetable, type TimetableMonth } from '@/components/timetable/timetable'
import { dayjs } from '@/lib/dates'

/** Keyed by quarter, so another quarter starts from its own first month. */
const props = defineProps<{ timetable: Timetable; editable: boolean }>()

const emit = defineEmits<{
	editTopics: [month: TimetableMonth]
	editExams: [month: TimetableMonth]
	editHolidays: [month: TimetableMonth]
	editBreaks: []
}>()

const months = computed(() => props.timetable.months)
// During a break this is the next month that counts.
const coming = months.value.find(({ date }) => !dayjs(date).isBefore(dayjs(), 'month'))
const picked = ref((coming ?? months.value[0]).date)
const month = computed(
	() => months.value.find((row) => row.date === picked.value) ?? months.value[0],
)
const options = computed(() =>
	months.value.map(({ date }) => ({ label: dayjs(date).format('MMMM'), value: date })),
)
</script>
