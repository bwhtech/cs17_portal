<template>
	<Dialog v-model:open="open" :title="`Exams in ${dayjs(month.date).format('MMMM YYYY')}`">
		<LoadError
			v-if="failed"
			title="Could not load the exams"
			:loading="examsCall.loading"
			@retry="examsCall.reload()"
		/>
		<Skeleton v-else-if="!examsCall.data" class="h-40 rounded-4" />
		<div v-else-if="exam" class="space-y-4">
			<Select
				v-if="exams.length > 1"
				label="Exam"
				:model-value="exam.name"
				:options="exams.map(({ name, title }) => ({ label: title, value: name }))"
				@update:model-value="pickExam(String($event))"
			/>
			<p v-else class="text-base-medium text-ink-gray-8">{{ exam.title }}</p>

			<ul v-if="rows.length" class="space-y-2">
				<li v-for="(row, index) in rows" :key="row.key" class="flex items-center gap-2">
					<Select
						v-model="row.subject"
						class="min-w-0 flex-1"
						placeholder="Subject"
						:options="subjectOptions(row.subject)"
						:aria-label="`Subject ${index + 1}`"
					/>
					<DatePicker
						v-model="row.date"
						class="min-w-0 flex-1"
						format="D MMM YYYY"
						placeholder="Date"
						:min="month.date"
						:max="lastDay"
						:aria-label="`Date of subject ${index + 1}`"
					/>
					<Button
						variant="ghost"
						icon="lucide-trash-2"
						tooltip="Remove"
						:aria-label="`Remove subject ${index + 1}`"
						@click="rows.splice(index, 1)"
					/>
				</li>
			</ul>

			<Button icon-left="lucide-plus" label="Add subject" @click="addRow" />
			<ErrorMessage :message="error" />
		</div>

		<template #actions>
			<div class="flex justify-end gap-2">
				<Button label="Cancel" @click="open = false" />
				<Button
					v-if="exam"
					variant="solid"
					theme="gray"
					label="Save"
					:loading="saveCall.loading || createCall.loading"
					@click="handleSave"
				/>
			</div>
		</template>
	</Dialog>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { Button, DatePicker, Dialog, ErrorMessage, Select, Skeleton, useCall } from 'frappe-ui'
import LoadError from '@/components/common/LoadError.vue'
import type { TimetableMonth } from '@/components/timetable/timetable'
import { useLoadFailed } from '@/composables/useLoadFailed'
import { dayjs } from '@/lib/dates'
import { frappeErrorMessage } from '@/lib/frappeError'
import { toast } from '@/lib/toast'
import { trySubmit } from '@/lib/trySubmit'

interface ExamSubject {
	subject: string
	/** Empty while the subject has no date. */
	date: string
}

interface WrittenExam {
	/** `NEW` for the exam that saving creates. */
	name: string
	title: string
	quarter: string | null
	start_date: string | null
	modified: string
	subjects: ExamSubject[]
}

interface ExamChoices {
	exams: WrittenExam[]
	subjects: { name: string; title: string }[]
}

/** Sets the exam dates of one month. Mounted once per opening, so it starts from the exam of `month`. */
const props = defineProps<{ cohort: string; quarter: string; month: TimetableMonth }>()

const open = defineModel<boolean>('open', { required: true })

const emit = defineEmits<{ saved: [] }>()

const examsCall = useCall<ExamChoices, { cohort: string }>({
	url: '/api/v2/method/cs17_portal.exam_dates.get_exams',
	params: () => ({ cohort: props.cohort }),
})
const failed = useLoadFailed(examsCall)

const NEW = 'new'
const inOrder = (list: WrittenExam[]) =>
	[...list].sort((a, b) => (a.quarter || a.title).localeCompare(b.quarter || b.title))
/** An exam made in Desk may have the quarter only in its name. */
const isOfQuarter = ({ quarter, title }: WrittenExam) => [quarter, title].includes(props.quarter)

/** In the order of the quarters, with one to create when this quarter has no exam yet. */
const exams = computed<WrittenExam[]>(() => {
	const saved = examsCall.data?.exams ?? []
	if (!examsCall.data || saved.some(isOfQuarter)) return inOrder(saved)
	const created = {
		name: NEW,
		title: `${props.quarter} (new)`,
		quarter: props.quarter,
		start_date: null,
		modified: '',
		subjects: [],
	}
	return inOrder([created, ...saved])
})

let lastKey = 0
const toRow = (row: ExamSubject) => ({ ...row, key: ++lastKey })

const lastDay = dayjs(props.month.date).endOf('month').format('YYYY-MM-DD')
const isInThisMonth = (date: string) => date.startsWith(props.month.date.slice(0, 7))

const picked = ref('')
const exam = computed(() => exams.value.find(({ name }) => name === picked.value))
const rows = ref<ReturnType<typeof toRow>[]>([])
const error = ref('')

watch(rows, () => (error.value = ''), { deep: true })

function isInMonth({ start_date, subjects }: WrittenExam): boolean {
	const dates = subjects.map(({ date }) => date).filter(Boolean)
	return (dates.length ? dates : [start_date ?? '']).some(isInThisMonth)
}

function pickExam(name: string) {
	picked.value = name
	rows.value = (exam.value?.subjects ?? []).filter(({ date }) => isInThisMonth(date)).map(toRow)
	if (!rows.value.length) addRow()
}

function addRow() {
	const last = rows.value.at(-1)?.date
	const next = last ? dayjs(last).add(1, 'day').format('YYYY-MM-DD') : ''
	rows.value.push(toRow({ subject: '', date: isInThisMonth(next) ? next : '' }))
}

/**
 * The subjects of the exam first, then the rest. The other rows' subjects are left out, because
 * a subject is in an exam once. One with a date in another month shows it: choosing it moves it.
 */
function subjectOptions(own: string) {
	const dates = new Map(exam.value?.subjects.map(({ subject, date }) => [subject, date]))
	const taken = new Set(rows.value.map(({ subject }) => subject))
	const options = (examsCall.data?.subjects ?? [])
		.filter(({ name }) => name === own || !taken.has(name))
		.map(({ name, title }) => {
			const date = dates.get(name)
			const moves = date && !isInThisMonth(date)
			return {
				label: moves ? `${title} (now ${dayjs(date).format('D MMM')})` : title,
				value: name,
			}
		})
	return [
		...options.filter(({ value }) => dates.has(value)),
		...options.filter(({ value }) => !dates.has(value)),
	]
}

// Not `onSuccess`: that runs before `data` holds the exams.
watch(
	() => examsCall.data,
	(data) => {
		const first = exams.value.find(isInMonth) ?? exams.value.find(isOfQuarter)
		if (data && first) pickExam(first.name)
	},
	{ immediate: true },
)

const saveCall = useCall<
	null,
	{ cohort: string; exam: string; month: string; modified: string; subjects: ExamSubject[] }
>({
	url: '/api/v2/method/cs17_portal.exam_dates.save_exam',
	method: 'POST',
	immediate: false,
})

const createCall = useCall<
	null,
	{ cohort: string; quarter: string; month: string; subjects: ExamSubject[] }
>({
	url: '/api/v2/method/cs17_portal.exam_dates.create_exam',
	method: 'POST',
	immediate: false,
})

async function handleSave() {
	if (!exam.value) return
	// A row without a subject is one that was never filled in.
	const subjects = rows.value
		.map(({ subject, date }) => ({ subject, date: date ?? '' }))
		.filter(({ subject }) => subject)
	if (subjects.some(({ date }) => !date)) {
		error.value = 'Choose a date for every subject.'
		return
	}
	const { cohort, quarter } = props
	const month = props.month.date
	const { name, modified } = exam.value
	const isNew = name === NEW
	if (isNew && !subjects.length) {
		error.value = 'Add at least one subject.'
		return
	}
	if (isNew) await trySubmit(createCall, { cohort, quarter, month, subjects })
	else await trySubmit(saveCall, { cohort, exam: name, month, modified, subjects })
	const failure = isNew ? createCall.error : saveCall.error
	if (failure) {
		error.value = frappeErrorMessage(failure, 'Could not save the exam dates.')
		return
	}
	toast.success('Exam dates saved')
	emit('saved')
	open.value = false
}
</script>
