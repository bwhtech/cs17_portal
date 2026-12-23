<template>
	<Dialog v-model:open="open" title="Class times">
		<div class="space-y-4">
			<p class="text-p-base text-ink-gray-6">
				These are the rows of the timetable. When a time changes, its classes move with it.
			</p>

			<ul class="space-y-2">
				<li v-for="(row, index) in rows" :key="row.key" class="flex items-center gap-2">
					<TimePicker
						v-model="row.start_time"
						class="min-w-0 flex-1"
						format="h:mm A"
						placeholder="Starts"
						:aria-label="`Start of class time ${index + 1}`"
					/>
					<span class="text-base text-ink-gray-5">to</span>
					<TimePicker
						v-model="row.end_time"
						class="min-w-0 flex-1"
						format="h:mm A"
						placeholder="Ends"
						:aria-label="`End of class time ${index + 1}`"
					/>
					<Button
						variant="ghost"
						icon="lucide-trash-2"
						tooltip="Remove"
						:aria-label="`Remove class time ${index + 1}`"
						:disabled="rows.length === 1"
						@click="rows.splice(index, 1)"
					/>
				</li>
			</ul>

			<Button icon-left="lucide-plus" label="Add time" @click="addRow" />

			<Alert v-if="removedClasses" theme="amber" :title="removalWarning" />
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
import { computed, ref, watch } from 'vue'
import { Alert, Button, Dialog, ErrorMessage, TimePicker, useCall } from 'frappe-ui'
import type { TimeRange, Timetable } from '@/components/timetable/timetable'
import { frappeErrorMessage } from '@/lib/frappeError'
import { toast } from '@/lib/toast'
import { trySubmit } from '@/lib/trySubmit'

interface SlotInput extends TimeRange {
	name?: string
}

const FIRST_TIMES: SlotInput[] = [
	{ start_time: '10:00', end_time: '11:30' },
	{ start_time: '11:30', end_time: '13:00' },
	{ start_time: '15:00', end_time: '17:00' },
]

/** Mounted once per opening, so the rows start from `timetable`. */
const props = defineProps<{ cohort: string; quarter: string; timetable: Timetable }>()

const open = defineModel<boolean>('open', { required: true })

const emit = defineEmits<{ saved: [] }>()

let lastKey = 0
const toRow = (slot: SlotInput) => ({ ...slot, key: ++lastKey })

const rows = ref((props.timetable.slots.length ? props.timetable.slots : FIRST_TIMES).map(toRow))
const error = ref('')

watch(rows, () => (error.value = ''), { deep: true })

function addRow() {
	rows.value.push(toRow({ start_time: rows.value.at(-1)?.end_time ?? '', end_time: '' }))
}

/** A class goes only when every class time it covers is removed. */
const removedClasses = computed(() => {
	const kept = new Set(rows.value.map((row) => row.name))
	return props.timetable.classes.filter((row) =>
		props.timetable.slots
			.filter((slot) => row.start_time <= slot.start_time && slot.end_time <= row.end_time)
			.every((slot) => !kept.has(slot.name)),
	).length
})
const removalWarning = computed(() =>
	removedClasses.value === 1
		? 'Saving also deletes 1 class at the removed time.'
		: `Saving also deletes ${removedClasses.value} classes at the removed times.`,
)

const saveCall = useCall<null, { cohort: string; quarter: string; slots: SlotInput[] }>({
	url: '/api/v2/method/cs17_portal.timetable.save_class_times',
	method: 'POST',
	immediate: false,
})

async function handleSave() {
	if (rows.value.some((row) => !row.start_time || !row.end_time)) {
		error.value = 'Every class time needs a start and an end.'
		return
	}
	await trySubmit(saveCall, {
		cohort: props.cohort,
		quarter: props.quarter,
		slots: rows.value.map(({ name, start_time, end_time }) => ({ name, start_time, end_time })),
	})
	if (saveCall.error) {
		error.value = frappeErrorMessage(saveCall.error, 'Could not save the class times.')
		return
	}
	toast.success('Class times saved')
	emit('saved')
	open.value = false
}
</script>
