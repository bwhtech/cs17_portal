<template>
	<Dialog v-model:open="open" :title="cell.class ? 'Edit class' : 'Add class'">
		<div class="space-y-4">
			<FormControl
				v-model="form.subject"
				class="[&_input::-webkit-calendar-picker-indicator]:!hidden"
				type="text"
				label="Subject"
				placeholder="English"
				maxlength="140"
				:list="subjectListId"
				autocomplete="off"
				autofocus
				required
				:error="subjectError"
			/>
			<datalist :id="subjectListId">
				<option v-for="subject in subjectsOf(timetable)" :key="subject" :value="subject" />
			</datalist>
			<FormControl
				v-model="form.sub_heading"
				type="text"
				label="Sub-heading"
				placeholder="Grammar"
				maxlength="140"
			/>
			<Combobox
				v-model="form.teacher"
				label="Teacher"
				placeholder="Choose a teacher"
				:options="teacherOptions"
			/>
			<Select v-model="form.day" label="Day" :options="DAYS" />
			<div class="grid grid-cols-2 gap-3">
				<Select v-model="form.start_time" label="Starts" :options="startOptions" />
				<Select v-model="form.end_time" label="Ends" :options="endOptions" />
			</div>
			<ErrorMessage :message="error" />
		</div>

		<template #actions>
			<div class="flex gap-2">
				<Button
					v-if="cell.class"
					theme="red"
					label="Delete"
					:loading="deleteCall.loading"
					:disabled="saveCall.loading"
					@click="handleDelete(cell.class)"
				/>
				<Button class="ml-auto" label="Cancel" @click="open = false" />
				<Button
					variant="solid"
					theme="gray"
					label="Save"
					:loading="saveCall.loading"
					:disabled="deleteCall.loading"
					@click="handleSave"
				/>
			</div>
		</template>
	</Dialog>
</template>

<script setup lang="ts">
import { computed, reactive, ref, useId, watch } from 'vue'
import { Button, Combobox, Dialog, ErrorMessage, FormControl, Select, useCall } from 'frappe-ui'
import {
	DAYS,
	formatTime,
	subjectsOf,
	type Timetable,
	type TimetableCell,
	type TimetableClass,
} from '@/components/timetable/timetable'
import { useFacultyMembers } from '@/composables/useFacultyMembers'
import { frappeErrorMessage } from '@/lib/frappeError'
import { toast } from '@/lib/toast'
import { trySubmit } from '@/lib/trySubmit'

/** Mounted once per opened box, so the form starts from `cell`. */
const props = defineProps<{
	cohort: string
	quarter: string
	timetable: Timetable
	cell: TimetableCell
}>()

const open = defineModel<boolean>('open', { required: true })

const emit = defineEmits<{ saved: [] }>()

const subjectListId = useId()
const subjectError = ref('')
const error = ref('')

const form = reactive({
	subject: props.cell.class?.subject ?? '',
	sub_heading: props.cell.class?.sub_heading ?? '',
	teacher: props.cell.class?.teacher?.user ?? null,
	day: props.cell.day,
	start_time: props.cell.start_time,
	end_time: props.cell.end_time,
})

const members = useFacultyMembers(props.cohort)

const teacherOptions = computed(() => {
	const teachers = [...(members.data ?? [])]
	// Someone who has since moved to another cohort still teaches this class.
	const current = props.cell.class?.teacher
	if (current && !teachers.some((teacher) => teacher.user === current.user))
		teachers.push(current)
	return [
		{ label: 'No teacher', value: '' },
		...teachers.map((teacher) => ({ label: teacher.full_name, value: teacher.user })),
	]
})

const startOptions = computed(() =>
	props.timetable.slots.map(({ start_time }) => ({
		label: formatTime(start_time),
		value: start_time,
	})),
)
const endOptions = computed(() =>
	props.timetable.slots
		.filter(({ start_time }) => start_time >= form.start_time)
		.map(({ end_time }) => ({ label: formatTime(end_time), value: end_time })),
)

watch(
	() => form.start_time,
	() => {
		if (form.end_time <= form.start_time) form.end_time = endOptions.value[0].value
	},
)
watch(form, () => {
	subjectError.value = ''
	error.value = ''
})

const saveCall = useCall<null, Record<string, string>>({
	url: '/api/v2/method/cs17_portal.timetable.save_class',
	method: 'POST',
	immediate: false,
})

const deleteCall = useCall<null, { cohort: string; quarter: string; class_name: string }>({
	url: '/api/v2/method/cs17_portal.timetable.delete_class',
	method: 'POST',
	immediate: false,
})

async function handleSave() {
	if (!form.subject.trim()) {
		subjectError.value = 'Subject is required.'
		return
	}
	await trySubmit(saveCall, {
		...form,
		teacher: form.teacher ?? '',
		cohort: props.cohort,
		quarter: props.quarter,
		class_name: props.cell.class?.name ?? '',
	})
	if (saveCall.error) {
		error.value = frappeErrorMessage(saveCall.error, 'Could not save the class.')
		return
	}
	finish('Class saved')
}

async function handleDelete(row: TimetableClass) {
	await trySubmit(deleteCall, {
		cohort: props.cohort,
		quarter: props.quarter,
		class_name: row.name,
	})
	if (deleteCall.error) {
		error.value = frappeErrorMessage(deleteCall.error, 'Could not delete the class.')
		return
	}
	finish('Class deleted')
}

function finish(message: string) {
	toast.success(message)
	emit('saved')
	open.value = false
}
</script>
