<template>
	<Dialog v-model:open="open" title="Break months">
		<div class="space-y-4">
			<p class="text-p-base text-ink-gray-6">
				A break month is skipped. Its quarter ends a month later, and the next quarters move
				with it.
			</p>

			<ul v-if="rows.length" class="space-y-2">
				<li v-for="(row, index) in rows" :key="row.key" class="flex items-center gap-2">
					<Select
						v-model="row.month"
						class="min-w-0 flex-1"
						placeholder="Month"
						:options="monthOptions(row.month)"
						:aria-label="`Break month ${index + 1}`"
					/>
					<Button
						variant="ghost"
						icon="lucide-trash-2"
						tooltip="Remove"
						:aria-label="`Remove break month ${index + 1}`"
						@click="rows.splice(index, 1)"
					/>
				</li>
			</ul>

			<Button icon-left="lucide-plus" label="Add month" @click="rows.push(toRow(''))" />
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
import { Button, Dialog, ErrorMessage, Select, useCall } from 'frappe-ui'
import type { Timetable } from '@/components/timetable/timetable'
import { dayjs } from '@/lib/dates'
import { frappeErrorMessage } from '@/lib/frappeError'
import { toast } from '@/lib/toast'
import { trySubmit } from '@/lib/trySubmit'

/** Six quarters of three months. */
const COUNTED_MONTHS = 18

/** Mounted once per opening, so the rows start from `timetable`. */
const props = defineProps<{ cohort: string; timetable: Timetable }>()

const open = defineModel<boolean>('open', { required: true })

const emit = defineEmits<{ saved: [] }>()

let lastKey = 0
const toRow = (month: string) => ({ month, key: ++lastKey })

const rows = ref(props.timetable.breaks.map(toRow))
const error = ref('')

watch(rows, () => (error.value = ''), { deep: true })

/** Every month until the end of the last quarter, which each break moves a month later. */
function monthOptions(own: string) {
	const taken = new Set(rows.value.map(({ month }) => month))
	return Array.from({ length: COUNTED_MONTHS + rows.value.length }, (_, index) =>
		dayjs(props.timetable.starts_on).add(index, 'month'),
	)
		.map((month) => ({ label: month.format('MMMM YYYY'), value: month.format('YYYY-MM-DD') }))
		.filter(({ value }) => value === own || !taken.has(value))
}

const saveCall = useCall<null, { cohort: string; months: string[] }>({
	url: '/api/v2/method/cs17_portal.timetable.save_breaks',
	method: 'POST',
	immediate: false,
})

async function handleSave() {
	await trySubmit(saveCall, {
		cohort: props.cohort,
		months: rows.value.map(({ month }) => month).filter(Boolean),
	})
	if (saveCall.error) {
		error.value = frappeErrorMessage(saveCall.error, 'Could not save the break months.')
		return
	}
	toast.success('Break months saved')
	emit('saved')
	open.value = false
}
</script>
