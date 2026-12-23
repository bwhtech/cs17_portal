<!-- A plain table, not `DataTable`: a class can cover more than one row. -->
<template>
	<div class="mx-auto max-w-[74rem] overflow-x-auto rounded-6 border border-outline-gray-2">
		<table class="w-full min-w-[63rem] table-fixed border-separate border-spacing-0">
			<caption class="sr-only">
				Weekly timetable
			</caption>
			<thead>
				<tr>
					<th class="w-26"><span class="sr-only">Time</span></th>
					<th
						v-for="day in DAYS"
						:key="day"
						scope="col"
						class="h-14 border-l border-outline-gray-2 px-2 text-center align-middle"
						:class="
							day === today
								? 'bg-surface-gray-2 text-base-semibold text-ink-gray-9'
								: 'text-base text-ink-gray-6'
						"
					>
						{{ day }}
						<span v-if="day === today" class="mt-1 block text-xs text-ink-gray-6">
							Today
						</span>
					</th>
				</tr>
			</thead>
			<tbody>
				<tr v-for="row in rows" :key="row.start_time">
					<template v-if="row.breakRuns">
						<td
							v-for="(run, index) in row.breakRuns"
							:key="index"
							:colspan="run.columns"
							class="h-9 border-t border-outline-gray-2 px-2 text-center text-sm tabular-nums text-ink-gray-6"
							:class="index > 0 && 'border-l'"
						>
							{{ run.label }}
						</td>
					</template>
					<template v-else>
						<th
							scope="row"
							:aria-label="formatTimeRange(row)"
							class="border-t border-outline-gray-2 px-2 text-center align-middle text-sm tabular-nums"
						>
							<span class="block text-sm-medium text-ink-gray-8">
								{{ formatTime(row.start_time) }}
							</span>
							<span class="mt-1 block text-ink-gray-6">
								{{ formatTime(row.end_time) }}
							</span>
						</th>
						<td
							v-for="cell in row.cells"
							:key="cell.day"
							:rowspan="rowsCoveredBy(cell)"
							class="h-24 border-l border-t border-outline-gray-2 p-0"
						>
							<TimetableBox
								:timetable="timetable"
								:cell="cell"
								:editable="editable"
								@select="emit('select', cell)"
							/>
						</td>
					</template>
				</tr>
			</tbody>
		</table>
	</div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import TimetableBox from '@/components/timetable/TimetableBox.vue'
import {
	DAYS,
	breakBetween,
	cellsOfDay,
	formatBreak,
	formatTime,
	formatTimeRange,
	todayIn,
	type TimeRange,
	type Timetable,
	type TimetableCell,
} from '@/components/timetable/timetable'

/** Neighbouring columns of a break row that no class runs through. */
interface BreakRun {
	columns: number
	label: string
}

interface WeekRow extends TimeRange {
	/** The classes that start here; `rowspan` carries them over later rows. */
	cells: TimetableCell[]
	breakRuns?: BreakRun[]
}

const props = defineProps<{ timetable: Timetable; editable: boolean }>()

const emit = defineEmits<{ select: [cell: TimetableCell] }>()

const today = computed(() => todayIn(props.timetable))

const cells = computed(() => DAYS.flatMap((day) => cellsOfDay(props.timetable, day)))

const rows = computed<WeekRow[]>(() =>
	props.timetable.slots.flatMap((slot, index, slots) => {
		const row = {
			start_time: slot.start_time,
			end_time: slot.end_time,
			cells: cells.value.filter((cell) => cell.start_time === slot.start_time),
		}
		const pause = breakBetween(slots[index - 1], slot)
		const breakRuns = pause && breakRunsOf(pause)
		return breakRuns ? [{ ...pause, cells: [], breakRuns }, row] : [row]
	}),
)

function rowsCoveredBy(cell: TimetableCell): number {
	return rows.value.filter(
		(row) => cell.start_time <= row.start_time && row.start_time < cell.end_time,
	).length
}

/** Null when a class runs through the break on every day. */
function breakRunsOf(pause: TimeRange): BreakRun[] | null {
	const isFree = (day: string) =>
		!cells.value.some(
			(cell) =>
				cell.day === day &&
				cell.start_time < pause.start_time &&
				pause.start_time < cell.end_time,
		)
	if (!DAYS.some(isFree)) return null

	// The time column is always free, so the first run starts there.
	const runs = [{ columns: 1, label: '' }]
	DAYS.forEach((day, index) => {
		if (!isFree(day)) return
		if (index === 0 || isFree(DAYS[index - 1])) runs[runs.length - 1].columns++
		else runs.push({ columns: 1, label: '' })
	})
	const longest = runs.reduce((best, run) => (run.columns > best.columns ? run : best))
	longest.label = formatBreak(pause)
	return runs
}
</script>
