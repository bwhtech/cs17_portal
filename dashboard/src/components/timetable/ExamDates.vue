<template>
	<MonthBox
		title="Exams"
		icon="lucide-timer"
		empty-text="No exams this month"
		edit-label="Edit exams"
		:empty="!month.exams.length"
		:editable="editable"
		@edit="emit('edit')"
	>
		<MonthDateRow
			v-for="exam in month.exams"
			:key="exam.name"
			:date="exam.date"
			:title="exam.subject ?? exam.title"
			:title-class="exam.subject ? subjectColor(timetable, exam.subject)?.text : undefined"
			:detail="detail(exam)"
		/>
	</MonthBox>
</template>

<script setup lang="ts">
import MonthBox from '@/components/timetable/MonthBox.vue'
import MonthDateRow from '@/components/timetable/MonthDateRow.vue'
import {
	subjectColor,
	type ExamDate,
	type Timetable,
	type TimetableMonth,
} from '@/components/timetable/timetable'
import { dayjs } from '@/lib/dates'

defineProps<{ timetable: Timetable; month: TimetableMonth; editable: boolean }>()

const emit = defineEmits<{ edit: [] }>()

function detail(exam: ExamDate): string {
	return [
		exam.subject && exam.title,
		exam.end_date && `Until ${dayjs(exam.end_date).format('ddd, D MMM')}`,
	]
		.filter(Boolean)
		.join(' · ')
}
</script>
