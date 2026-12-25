<template>
	<Dialog
		v-model:open="open"
		:title="`Holidays / Parents' Day in ${dayjs(month.date).format('MMMM YYYY')}`"
	>
		<div class="space-y-4">
			<ul v-if="rows.length" class="space-y-4 sm:space-y-2">
				<li
					v-for="(row, index) in rows"
					:key="row.key"
					class="grid grid-cols-[1fr_1fr_auto] items-center gap-2 sm:grid-cols-[1fr_8.5rem_8.5rem_auto]"
				>
					<TextInput
						v-model="row.title"
						class="col-span-2 min-w-0 sm:col-span-1"
						placeholder="Name"
						:aria-label="`Name of holiday ${index + 1}`"
					/>
					<DatePicker
						v-model="row.date"
						class="min-w-0"
						format="D MMM YYYY"
						placeholder="From"
						:min="month.date"
						:max="lastDay"
						:aria-label="`First day of holiday ${index + 1}`"
					/>
					<DatePicker
						v-model="row.end_date"
						class="min-w-0"
						format="D MMM YYYY"
						placeholder="To (optional)"
						:min="row.date || month.date"
						:aria-label="`Last day of holiday ${index + 1}`"
					/>
					<Button
						class="col-start-3 row-start-1 sm:col-start-4"
						variant="ghost"
						icon="lucide-trash-2"
						tooltip="Remove"
						:aria-label="`Remove holiday ${index + 1}`"
						@click="rows.splice(index, 1)"
					/>
				</li>
			</ul>

			<Button icon-left="lucide-plus" label="Add holiday" @click="addRow" />

			<div class="space-y-2 border-t border-outline-gray-2 pt-4">
				<h3 class="text-base-medium text-ink-orange-8">Parents' Day</h3>
				<ul v-if="parentsDays.length" class="space-y-2">
					<li
						v-for="(row, index) in parentsDays"
						:key="row.key"
						class="flex items-center gap-2"
					>
						<DatePicker
							v-model="row.date"
							class="min-w-0 flex-1"
							format="D MMM YYYY"
							placeholder="Date"
							:min="month.date"
							:max="lastDay"
							:aria-label="`Parents' Day ${index + 1}`"
						/>
						<Button
							variant="ghost"
							icon="lucide-trash-2"
							tooltip="Remove"
							:aria-label="`Remove Parents' Day ${index + 1}`"
							@click="parentsDays.splice(index, 1)"
						/>
					</li>
				</ul>
				<Button
					icon-left="lucide-plus"
					label="Add Parents' Day"
					@click="parentsDays.push(toDay(''))"
				/>
			</div>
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
const toRow = ({ title, date, end_date }: HolidayInput) => ({
	title,
	date,
	end_date: end_date ?? '',
	key: ++lastKey,
})
const addRow = () => rows.value.push(toRow({ title: '', date: '', end_date: null }))

const rows = ref(props.month.holidays.map(toRow))
const toDay = (date: string) => ({ date, key: ++lastKey })
const parentsDays = ref(props.month.parents_days.map(toDay))
const error = ref('')
if (!rows.value.length) addRow()

watch([rows, parentsDays], () => (error.value = ''), { deep: true })

const saveCall = useCall<
	null,
	{ cohort: string; month: string; holidays: HolidayInput[]; parents_days: string[] }
>({
	url: '/api/v2/method/cs17_portal.timetable.save_holidays',
	method: 'POST',
	immediate: false,
})

async function handleSave() {
	// A row left blank is not a holiday.
	const holidays = rows.value
		.map(({ title, date, end_date }) => ({
			title: title.trim(),
			date: date ?? '',
			end_date: end_date || null,
		}))
		.filter(({ title, date, end_date }) => title || date || end_date)
	if (holidays.some(({ title, date }) => !title || !date)) {
		error.value = 'Every holiday needs a name and a date.'
		return
	}
	if (holidays.some(({ date, end_date }) => end_date && end_date < date)) {
		error.value = 'A holiday cannot end before it starts.'
		return
	}
	await trySubmit(saveCall, {
		cohort: props.cohort,
		month: props.month.date,
		holidays,
		parents_days: parentsDays.value.map(({ date }) => date).filter(Boolean),
	})
	if (saveCall.error) {
		error.value = frappeErrorMessage(saveCall.error, 'Could not save the changes.')
		return
	}
	toast.success('Saved')
	emit('saved')
	open.value = false
}
</script>
