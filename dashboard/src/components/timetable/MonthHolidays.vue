<template>
	<MonthBox
		title="Holidays"
		icon="lucide-palmtree"
		empty-text="No holidays this month"
		edit-label="Edit holidays"
		:empty="!month.holidays.length"
		:editable="editable"
		@edit="emit('edit')"
	>
		<MonthDateRow
			v-for="holiday in month.holidays"
			:key="holiday.name"
			:date="holiday.date"
			:title="holiday.title"
		/>
	</MonthBox>
</template>

<script setup lang="ts">
import MonthBox from '@/components/timetable/MonthBox.vue'
import MonthDateRow from '@/components/timetable/MonthDateRow.vue'
import type { TimetableMonth } from '@/components/timetable/timetable'

defineProps<{ month: TimetableMonth; editable: boolean }>()

const emit = defineEmits<{ edit: [] }>()
</script>
