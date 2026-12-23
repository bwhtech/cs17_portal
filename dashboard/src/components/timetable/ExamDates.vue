<template>
	<section class="rounded-6 border border-outline-gray-2 p-4" :aria-labelledby="titleId">
		<div class="flex min-h-7 items-center justify-between gap-3">
			<h2 :id="titleId" class="text-lg-semibold text-ink-gray-8">Exam dates</h2>
			<Button
				v-if="editable"
				icon-left="lucide-pencil"
				label="Edit exams"
				@click="emit('edit')"
			/>
		</div>
		<ul v-if="month.exams.length" class="mt-1 divide-y divide-outline-gray-1">
			<li v-for="exam in month.exams" :key="exam.name" class="flex items-center gap-4 py-2.5">
				<div class="w-9 shrink-0 text-center tabular-nums">
					<p class="text-lg-semibold text-ink-gray-8">
						{{ dayjs(exam.date).format('D') }}
					</p>
					<p class="mt-1 text-xs text-ink-gray-6">{{ dayjs(exam.date).format('ddd') }}</p>
				</div>
				<div class="min-w-0 flex-1">
					<p
						class="break-words text-base-medium"
						:class="
							(exam.subject && subjectColor(timetable, exam.subject)?.text) ||
							'text-ink-gray-8'
						"
					>
						{{ exam.subject ?? exam.title }}
					</p>
					<p
						v-if="detail(exam)"
						class="mt-1.5 break-words text-sm tabular-nums text-ink-gray-6"
					>
						{{ detail(exam) }}
					</p>
				</div>
			</li>
		</ul>
		<p v-else class="mt-3 text-p-sm text-ink-gray-6">No exams this month</p>
	</section>
</template>

<script setup lang="ts">
import { useId } from 'vue'
import { Button } from 'frappe-ui'
import {
	subjectColor,
	type ExamDate,
	type Timetable,
	type TimetableMonth,
} from '@/components/timetable/timetable'
import { dayjs } from '@/lib/dates'

defineProps<{ timetable: Timetable; month: TimetableMonth; editable: boolean }>()

const emit = defineEmits<{ edit: [] }>()

const titleId = useId()

function detail(exam: ExamDate): string {
	return [
		exam.subject && exam.title,
		exam.end_date && `Until ${dayjs(exam.end_date).format('ddd, D MMM')}`,
	]
		.filter(Boolean)
		.join(' · ')
}
</script>
