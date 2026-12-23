<template>
	<Dialog v-model:open="open" :title="`Topics in ${dayjs(month.date).format('MMMM YYYY')}`">
		<div class="space-y-4">
			<p class="text-p-base text-ink-gray-6">
				{{
					subjects.length
						? 'Write one topic per line.'
						: 'Add a class with a teacher first. Its subject then shows up here.'
				}}
			</p>
			<FormControl
				v-for="subject in subjects"
				:key="subject"
				v-model="form[subject]"
				type="textarea"
				:rows="3"
				:label="subject"
			/>
			<ErrorMessage :message="error" />
		</div>

		<template #actions>
			<div class="flex justify-end gap-2">
				<Button label="Cancel" @click="open = false" />
				<Button
					v-if="subjects.length"
					variant="solid"
					theme="gray"
					label="Save"
					:loading="saveCall.loading"
					@click="handleSave"
				/>
			</div>
		</template>
	</Dialog>
</template>

<script setup lang="ts">
import { reactive, ref, watch } from 'vue'
import { Button, Dialog, ErrorMessage, FormControl, useCall } from 'frappe-ui'
import {
	taughtSubjects,
	type Timetable,
	type TimetableMonth,
} from '@/components/timetable/timetable'
import { dayjs } from '@/lib/dates'
import { frappeErrorMessage } from '@/lib/frappeError'
import { toast } from '@/lib/toast'
import { trySubmit } from '@/lib/trySubmit'

/** Mounted once per opening, so the form starts from `month`. */
const props = defineProps<{
	cohort: string
	quarter: string
	timetable: Timetable
	month: TimetableMonth
}>()

const open = defineModel<boolean>('open', { required: true })

const emit = defineEmits<{ saved: [] }>()

const saved = Object.fromEntries(
	props.month.topics.map(({ subject, topics }) => [subject, topics.join('\n')]),
)
// A subject that left the timetable keeps its topics, so it stays editable.
const subjects = [...new Set([...taughtSubjects(props.timetable), ...Object.keys(saved)])]
const form = reactive<Record<string, string>>(
	Object.fromEntries(subjects.map((subject) => [subject, saved[subject] ?? ''])),
)
const error = ref('')

watch(form, () => (error.value = ''))

const saveCall = useCall<
	null,
	{ cohort: string; quarter: string; month: string; topics: Record<string, string> }
>({
	url: '/api/v2/method/cs17_portal.timetable.save_topics',
	method: 'POST',
	immediate: false,
})

async function handleSave() {
	// Only what changed, so two faculty can fill in different subjects at once.
	const topics = Object.fromEntries(
		Object.entries(form).filter(([subject, text]) => text !== (saved[subject] ?? '')),
	)
	await trySubmit(saveCall, {
		cohort: props.cohort,
		quarter: props.quarter,
		month: props.month.date,
		topics,
	})
	if (saveCall.error) {
		error.value = frappeErrorMessage(saveCall.error, 'Could not save the topics.')
		return
	}
	toast.success('Topics saved')
	emit('saved')
	open.value = false
}
</script>
