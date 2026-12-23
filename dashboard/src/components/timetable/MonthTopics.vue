<template>
	<section class="rounded-6 border border-outline-gray-2 p-4" :aria-labelledby="titleId">
		<div class="flex min-h-7 items-center justify-between gap-3">
			<h2 :id="titleId" class="text-lg-semibold text-ink-gray-8">
				Topics in {{ dayjs(month.date).format('MMMM YYYY') }}
			</h2>
			<Button
				v-if="editable"
				icon-left="lucide-pencil"
				label="Edit topics"
				@click="emit('edit')"
			/>
		</div>

		<div v-if="month.topics.length" class="mt-3 grid gap-5 sm:grid-cols-3 sm:gap-4">
			<div v-for="row in month.topics" :key="row.subject" class="min-w-0">
				<h3
					class="break-words text-base-medium"
					:class="subjectColor(timetable, row.subject)?.text ?? 'text-ink-gray-8'"
				>
					{{ row.subject }}
				</h3>
				<ul class="mt-2 space-y-1.5">
					<li
						v-for="(topic, index) in row.topics"
						:key="index"
						class="break-words text-p-sm text-ink-gray-7"
					>
						{{ topic }}
					</li>
				</ul>
			</div>
		</div>
		<p v-else class="mt-3 text-p-sm text-ink-gray-6">No topics yet</p>
	</section>
</template>

<script setup lang="ts">
import { useId } from 'vue'
import { Button } from 'frappe-ui'
import { subjectColor, type Timetable, type TimetableMonth } from '@/components/timetable/timetable'
import { dayjs } from '@/lib/dates'

defineProps<{ timetable: Timetable; month: TimetableMonth; editable: boolean }>()

const emit = defineEmits<{ edit: [] }>()

const titleId = useId()
</script>
