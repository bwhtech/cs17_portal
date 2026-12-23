<template>
	<Dialog v-model:open="open" :title="`Holidays in ${dayjs(month.date).format('MMMM YYYY')}`">
		<div class="space-y-4">
			<ul v-if="rows.length" class="space-y-2">
				<li v-for="(row, index) in rows" :key="row.key" class="flex items-center gap-2">
					<TextInput
						v-model="row.title"
						class="min-w-0 flex-1"
						placeholder="Name"
						:aria-label="`Name of holiday ${index + 1}`"
					/>
					<DatePicker
						v-model="row.date"
						class="min-w-0 flex-1"
						format="D MMM YYYY"
						placeholder="Date"
						:min="month.date"
						:max="lastDay"
						:aria-label="`Date of holiday ${index + 1}`"
					/>
					<Button
						variant="ghost"
						icon="lucide-trash-2"
						tooltip="Remove"
						:aria-label="`Remove holiday ${index + 1}`"
						@click="rows.splice(index, 1)"
					/>
				</li>
			</ul>

			<Button icon-left="lucide-plus" label="Add holiday" @click="addRow" />
			<ErrorMessage :message="error" />
		</div>

		<template #actions>
			<div class="flex justify-end gap-2">
				<Button label="Cancel" @click="open = false" />
				<Button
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
import { ref, watch } from 'vue'
import { Button, DatePicker, Dialog, ErrorMessage, TextInput, useCall } from 'frappe-ui'
import type { Holiday, TimetableMonth } from '@/components/timetable/timetable'
import { dayjs } from '@/lib/dates'
import { frappeErrorMessage } from '@/lib/frappeError'
import { toast } from '@/lib/toast'
import { trySubmit } from '@/lib/trySubmit'

type HolidayInput = Omit<Holiday, 'name'>

/** Mounted once per opening, so the rows start from `month`. */
const props = defineProps<{ cohort: string; month: TimetableMonth }>()

const open = defineModel<boolean>('open', { required: true })

const emit = defineEmits<{ saved: [] }>()

const lastDay = dayjs(props.month.date).endOf('month').format('YYYY-MM-DD')

let lastKey = 0
const toRow = ({ title, date }: HolidayInput) => ({ title, date, key: ++lastKey })
const addRow = () => rows.value.push(toRow({ title: '', date: '' }))

const rows = ref(props.month.holidays.map(toRow))
const error = ref('')
if (!rows.value.length) addRow()

watch(rows, () => (error.value = ''), { deep: true })

const saveCall = useCall<null, { cohort: string; month: string; holidays: HolidayInput[] }>({
	url: '/api/v2/method/cs17_portal.timetable.save_holidays',
	method: 'POST',
	immediate: false,
})

async function handleSave() {
	// A row left blank is not a holiday.
	const holidays = rows.value
		.map(({ title, date }) => ({ title: title.trim(), date: date ?? '' }))
		.filter(({ title, date }) => title || date)
	if (holidays.some(({ title, date }) => !title || !date)) {
		error.value = 'Every holiday needs a name and a date.'
		return
	}
	await trySubmit(saveCall, { cohort: props.cohort, month: props.month.date, holidays })
	if (saveCall.error) {
		error.value = frappeErrorMessage(saveCall.error, 'Could not save the holidays.')
		return
	}
	toast.success('Holidays saved')
	emit('saved')
	open.value = false
}
</script>
