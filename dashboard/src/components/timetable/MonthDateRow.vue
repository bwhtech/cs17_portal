<template>
	<li class="flex items-center gap-4 py-2.5">
		<div class="w-9 shrink-0 text-center tabular-nums">
			<p class="text-lg-semibold text-ink-gray-8">{{ dayjs(date).format('D') }}</p>
			<p class="mt-1 text-xs text-ink-gray-6">{{ dayjs(date).format('ddd') }}</p>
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
import { dayjs } from '@/lib/dates'

defineProps<{ date: string; title: string; titleClass?: string; detail?: string }>()
</script>
