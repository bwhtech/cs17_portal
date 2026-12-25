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
			:end-date="exam.end_date"
			:title="exam.subject ?? exam.title"
			:title-class="exam.subject ? subjectColor(timetable, exam.subject)?.text : undefined"
			:detail="exam.subject ? exam.title : undefined"
		/>
	</MonthBox>
</template>

<script setup lang="ts">
import MonthBox from '@/components/timetable/MonthBox.vue'
import MonthDateRow from '@/components/timetable/MonthDateRow.vue'
import { subjectColor, type Timetable, type TimetableMonth } from '@/components/timetable/timetable'

defineProps<{ timetable: Timetable; month: TimetableMonth; editable: boolean }>()

const emit = defineEmits<{ edit: [] }>()
</script>
