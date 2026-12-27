<template>
	<DataTable
		:columns="columns"
		:rows="calls"
		:row-key="(row: EnglishCallRow) => row.name"
		:loading="loading"
		:row-height="60"
		:on-row-click="open"
		:is-row-clickable="(row: EnglishCallRow) => !isBeingSaved(row)"
		empty="No calls yet."
	>
		<template #cell-scenario="{ row }">
			<RowTitle v-if="isDesktop" :title="row.scenario">
				<span class="text-ink-gray-6">{{ formatDateTime(row.started_at) }}</span>
			</RowTitle>
			<!-- The click goes on to the card. The button is for the keyboard. -->
			<component
				:is="isBeingSaved(row) ? 'div' : 'button'"
				v-else
				class="flex min-h-11 w-full items-center gap-2 text-left"
			>
				<RowTitle class="flex-1" :title="row.scenario">
					<span class="text-ink-gray-6">{{ summary(row) }}</span>
				</RowTitle>
				<Badge v-if="badge(row)" v-bind="badge(row)" />
				<span
					v-if="!isBeingSaved(row)"
					class="lucide-chevron-right size-4 shrink-0 text-ink-gray-5"
					aria-hidden="true"
				/>
			</component>
		</template>
		<template #cell-duration="{ row }">
			<span class="tabular-nums text-ink-gray-7">{{
				row.duration ? clock(row.duration) : '—'
			}}</span>
		</template>
		<template #cell-homework="{ row }">
			<span class="tabular-nums text-ink-gray-7">{{ homework(row) || '—' }}</span>
		</template>
		<template #cell-review="{ row }">
			<Badge v-if="badge(row)" v-bind="badge(row)" />
			<span
				v-if="!isBeingSaved(row)"
				class="lucide-chevron-right ml-auto size-4 shrink-0 text-ink-gray-5"
				aria-hidden="true"
			/>
		</template>
	</DataTable>

	<CallDialog
		v-if="opened"
		:key="opened.name"
		v-model:open="dialogOpen"
		:row="opened"
		:student-name="studentName"
	/>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { Badge } from 'frappe-ui'
import DataTable, { type Column } from '@/components/common/DataTable.vue'
import RowTitle from '@/components/common/RowTitle.vue'
import { useBreakpoint } from '@/composables/useBreakpoint'
import { formatDate, formatDateTime } from '@/lib/dates'
import CallDialog from './CallDialog.vue'
import { clock, isBeingSaved, type EnglishCallRow } from './english'

const props = defineProps<{ calls: EnglishCallRow[]; loading?: boolean; studentName?: string }>()

const { isDesktop } = useBreakpoint()

const opened = ref<EnglishCallRow>()
const dialogOpen = ref(false)

function open(row: EnglishCallRow) {
	if (isBeingSaved(row)) return
	opened.value = row
	dialogOpen.value = true
}

/** Only what is not normal: a call with a review needs no mark. */
function badge(row: EnglishCallRow) {
	if (row.concern) return { label: 'Talk to them today', theme: 'red' as const }
	if (isBeingSaved(row)) return { label: 'Getting ready', theme: 'amber' as const }
}

const homework = (row: EnglishCallRow) =>
	row.homework_total ? `${row.homework_done} of ${row.homework_total}` : ''

/** A phone has no room for columns. */
const summary = (row: EnglishCallRow) =>
	[
		formatDate(row.started_at),
		row.duration && clock(row.duration),
		homework(row) && `${homework(row)} done`,
	]
		.filter(Boolean)
		.join(' · ')

const CALL: Column = { header: 'Call', key: 'scenario', variant: 'primary' }
const columns = computed<Column[]>(() => {
	if (!isDesktop.value) return [CALL]
	const hasBadge = props.calls.some(badge)
	// The faculty page is wide, and has concerns to show.
	const needsRoom = hasBadge || Boolean(props.studentName)
	return [
		{ ...CALL, width: needsRoom ? 'minmax(12rem,min(34%,17rem))' : 'minmax(12rem,1fr)' },
		{ header: 'Length', key: 'duration', width: 'minmax(4rem,6rem)' },
		{ header: 'Homework', key: 'homework', width: 'minmax(5rem,8rem)' },
		{
			// No heading over cells that hold only an arrow.
			header: hasBadge ? 'Review' : '',
			key: 'review',
			width: needsRoom ? 'minmax(8.5rem,1fr)' : '2.5rem',
		},
	]
})
</script>
