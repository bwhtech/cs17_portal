<template>
	<DataTable
		:columns="columns"
		:rows="calls"
		:row-key="(row: EnglishCallRow) => row.name"
		:loading="loading"
		:row-height="60"
		:on-row-click="open"
		empty="No calls yet."
	>
		<template #cell-scenario="{ row }">
			<RowTitle :title="row.scenario">{{ formatDateTime(row.started_at) }}</RowTitle>
		</template>
		<template #cell-duration="{ row }">
			<span class="tabular-nums text-ink-gray-7">{{
				row.duration ? clock(row.duration) : '—'
			}}</span>
		</template>
		<template #cell-homework="{ row }">
			<span class="tabular-nums text-ink-gray-7">{{
				row.homework_total ? `${row.homework_done} of ${row.homework_total}` : '—'
			}}</span>
		</template>
		<template #cell-status="{ row }">
			<Badge v-if="row.concern" label="Check on them" theme="red" />
			<Badge v-else-if="isBeingSaved(row)" label="Getting ready" theme="amber" />
			<Badge v-else label="Ready" theme="green" />
		</template>
	</DataTable>

	<CallDialog
		v-if="opened"
		v-model:open="dialogOpen"
		:call-name="opened.name"
		:student-name="studentName"
	/>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Badge } from 'frappe-ui'
import DataTable, { type Column } from '@/components/common/DataTable.vue'
import RowTitle from '@/components/common/RowTitle.vue'
import { formatDateTime } from '@/lib/dates'
import CallDialog from './CallDialog.vue'
import { clock, isBeingSaved, type EnglishCallRow } from './english'

defineProps<{ calls: EnglishCallRow[]; loading?: boolean; studentName?: string }>()

const opened = ref<EnglishCallRow>()
const dialogOpen = ref(false)

function open(row: EnglishCallRow) {
	if (isBeingSaved(row)) return
	opened.value = row
	dialogOpen.value = true
}

const columns: Column[] = [
	{ header: 'Call', key: 'scenario', variant: 'primary' },
	{ header: 'Length', key: 'duration', width: '5rem' },
	{ header: 'Homework', key: 'homework', width: '6rem' },
	{ header: 'Status', key: 'status', width: '8rem' },
]
</script>
