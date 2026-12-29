<template>
	<div class="text-pretty space-y-3">
		<div v-for="(line, index) in lines" :key="index">
			<p v-if="!line.role">{{ line.text }}</p>
			<div v-else class="border-l-2 border-outline-gray-2 pl-3">
				<p class="text-sm-medium text-ink-gray-6">{{ line.role }}</p>
				<p class="text-ink-gray-9">{{ line.text }}</p>
			</div>
		</div>
	</div>
</template>

<script setup lang="ts">
import type { StoryLine } from './english'

defineProps<{ lines: StoryLine[] }>()
</script>
