<template>
	<ul class="space-y-3">
		<li v-for="line in lines" :key="line.id">
			<p class="text-xs text-ink-gray-5">
				{{ line.who === 'tutor' ? character : studentLabel }}
			</p>
			<p class="mt-0.5 break-words text-p-base text-ink-gray-8">{{ line.text }}</p>
		</li>
	</ul>
</template>

<script setup lang="ts">
import type { SpokenLine } from '@/composables/useEnglishCall'
import type { CharacterName } from './characters'

withDefaults(
	defineProps<{ lines: SpokenLine[]; character: CharacterName; studentLabel?: string }>(),
	{ studentLabel: 'You' },
)
</script>
