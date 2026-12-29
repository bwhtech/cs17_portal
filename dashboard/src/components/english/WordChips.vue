<template>
	<ul class="flex flex-wrap gap-2">
		<li
			v-for="(word, index) in words"
			:key="index"
			class="rounded-4 bg-surface-gray-1 px-3 py-2"
		>
			<p class="text-base-medium text-ink-gray-9">{{ word.text }}</p>
			<p class="mt-1 text-p-base text-ink-gray-7" lang="hi">{{ word.meaning }}</p>
		</li>
	</ul>
</template>

<script setup lang="ts">
defineProps<{ words: { text: string; meaning: string }[] }>()
</script>
