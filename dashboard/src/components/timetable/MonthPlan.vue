<!-- The months of one quarter: what is taught, and when the exams are. -->
<template>
	<div class="space-y-4">
		<TabButtons
			v-model="picked"
			fluid
			class="mx-auto md:max-w-80"
			aria-label="Month"
			:options="options"
		/>
		<div class="grid gap-4 md:grid-cols-3">
			<MonthTopics
				class="md:col-span-2"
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
		</div>
	</div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { TabButtons } from 'frappe-ui'
import ExamDates from '@/components/timetable/ExamDates.vue'
import MonthTopics from '@/components/timetable/MonthTopics.vue'
import { isThisMonth, type Timetable, type TimetableMonth } from '@/components/timetable/timetable'
import { dayjs } from '@/lib/dates'

/** Keyed by quarter, so another quarter starts from its own first month. */
const props = defineProps<{ timetable: Timetable; editable: boolean }>()

const emit = defineEmits<{
	editTopics: [month: TimetableMonth]
	editExams: [month: TimetableMonth]
}>()

const months = computed(() => props.timetable.months)
const picked = ref((months.value.find(isThisMonth) ?? months.value[0]).date)
const month = computed(
	() => months.value.find((row) => row.date === picked.value) ?? months.value[0],
)
const options = computed(() =>
	months.value.map(({ date }) => ({ label: dayjs(date).format('MMMM'), value: date })),
)
</script>
