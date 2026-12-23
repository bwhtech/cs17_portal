<template>
	<MonthBox
		title="Topics"
		icon="lucide-book-open"
		empty-text="No topics yet"
		edit-label="Edit topics"
		:empty="!month.topics.length"
		:editable="editable"
		@edit="emit('edit')"
	>
		<li v-for="row in month.topics" :key="row.subject" class="py-2.5">
			<h3
				class="break-words text-base-medium"
				:class="subjectColor(timetable, row.subject)?.text ?? 'text-ink-gray-8'"
			>
				{{ row.subject }}
			</h3>
			<p class="mt-1 break-words text-p-sm text-ink-gray-7">{{ row.topics.join(' · ') }}</p>
		</li>
	</MonthBox>
</template>

<script setup lang="ts">
import MonthBox from '@/components/timetable/MonthBox.vue'
import { subjectColor, type Timetable, type TimetableMonth } from '@/components/timetable/timetable'

defineProps<{ timetable: Timetable; month: TimetableMonth; editable: boolean }>()

const emit = defineEmits<{ edit: [] }>()
</script>
