<template>
	<li class="flex items-center gap-3 py-2.5">
		<div class="w-14 shrink-0 tabular-nums">
			<p class="whitespace-nowrap text-lg-semibold text-ink-gray-8">{{ days.main }}</p>
			<p class="mt-1 whitespace-nowrap text-xs text-ink-gray-6">
				{{ days.sub }}
			</p>
		</div>
		<div class="min-w-0 flex-1">
			<p class="break-words text-base-medium" :class="titleClass || 'text-ink-gray-8'">
				{{ title }}
			</p>
			<p v-if="detail" class="mt-1.5 break-words text-sm text-ink-gray-6">{{ detail }}</p>
		</div>
	</li>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { dayjs } from '@/lib/dates'

const props = defineProps<{
	date: string
	/** The last day, when it is more than one. */
	endDate?: string | null
	title: string
	titleClass?: string
	detail?: string
}>()

/** "14 / Wed", "14–17 / Wed–Sat" or, into the next month, "29 Apr / to 2 May". */
const days = computed(() => {
	const first = dayjs(props.date)
	if (!props.endDate) return { main: first.format('D'), sub: first.format('ddd') }
	const last = dayjs(props.endDate)
	if (!last.isSame(first, 'month')) {
		return { main: first.format('D MMM'), sub: `to ${last.format('D MMM')}` }
	}
	return {
		main: `${first.format('D')}–${last.format('D')}`,
		sub: `${first.format('ddd')}–${last.format('ddd')}`,
	}
})
</script>
