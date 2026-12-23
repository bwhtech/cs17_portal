<!-- The phone layout: one day at a time, since a week does not fit. -->
<template>
	<div class="space-y-4">
		<TabButtons v-model="day" fluid aria-label="Day" :options="dayOptions" />

		<ol class="space-y-4">
			<li v-for="{ cell, pause } in items" :key="cell.start_time">
				<p
					v-if="pause"
					class="mb-4 border-y border-outline-gray-1 py-2 text-center text-sm tabular-nums text-ink-gray-6"
				>
					{{ formatBreak(pause) }}
				</p>
				<p class="mb-1.5 text-center text-sm tabular-nums text-ink-gray-6">
					{{ formatTimeRange(cell) }}
				</p>
				<div class="grid min-h-20">
					<TimetableBox
						class="rounded-5 border border-outline-gray-1"
						:timetable="timetable"
						:cell="cell"
						:editable="editable"
						@select="emit('select', cell)"
					/>
				</div>
			</li>
		</ol>
	</div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { TabButtons } from 'frappe-ui'
import TimetableBox from '@/components/timetable/TimetableBox.vue'
import {
	DAYS,
	breakBetween,
	cellsOfDay,
	formatBreak,
	formatTimeRange,
	todayName,
	type Timetable,
	type TimetableCell,
} from '@/components/timetable/timetable'

const props = defineProps<{ timetable: Timetable; editable: boolean }>()

const emit = defineEmits<{ select: [cell: TimetableCell] }>()

const day = ref(DAYS.includes(todayName()) ? todayName() : DAYS[0])
const items = computed(() =>
	cellsOfDay(props.timetable, day.value).map((cell, index, cells) => ({
		cell,
		pause: breakBetween(cells[index - 1], cell),
	})),
)
const dayOptions = DAYS.map((name) => ({ label: name.slice(0, 3), value: name }))
</script>
