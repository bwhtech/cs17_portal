<!-- Holidays and Parents' Days in one list by date. -->
<template>
	<MonthBox
		title="Holidays / Parents' Day"
		icon="lucide-palmtree"
		:empty-text="`No holidays this month\n${notDecided}`"
		edit-label="Edit holidays and Parents' Day"
		:empty="!days.length"
		:editable="editable"
		@edit="emit('edit')"
	>
		<MonthDateRow
			v-for="day in days"
			:key="day.key"
			:class="day.isParentsDay && '-mx-2 rounded-4 bg-surface-orange-1 px-2'"
			:date="day.date"
			:end-date="day.end_date"
			:title="day.title"
			:title-class="day.isParentsDay ? 'text-ink-orange-8' : undefined"
		/>
		<li v-if="!month.parents_days.length" class="py-2.5 text-p-sm text-ink-gray-6">
			{{ notDecided }}
		</li>
	</MonthBox>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import MonthBox from '@/components/timetable/MonthBox.vue'
import MonthDateRow from '@/components/timetable/MonthDateRow.vue'
import type { TimetableMonth } from '@/components/timetable/timetable'
import { dayjs } from '@/lib/dates'

const props = defineProps<{ month: TimetableMonth; editable: boolean }>()

const emit = defineEmits<{ edit: [] }>()

const notDecided = computed(
	() => `Parents' Day not decided for ${dayjs(props.month.date).format('MMMM')}`,
)

const days = computed(() =>
	[
		...props.month.holidays.map((row) => ({ ...row, key: row.name, isParentsDay: false })),
		...props.month.parents_days.map((date) => ({
			key: `parents-${date}`,
			title: "Parents' Day",
			date,
			end_date: null,
			isParentsDay: true,
		})),
	].sort((a, b) => a.date.localeCompare(b.date)),
)
</script>
