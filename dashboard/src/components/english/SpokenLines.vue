<template>
	<ul class="space-y-5">
		<li v-for="line in lines" :key="line.id">
			<p class="text-sm-medium" :style="{ color: speakers[line.who].color }">
				{{ speakers[line.who].name }}
			</p>
			<p class="mt-0.5 break-words text-p-base text-ink-gray-8">{{ line.text }}</p>
		</li>
	</ul>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { SpokenLine } from '@/composables/useEnglishCall'
import { CHARACTERS, type CharacterName } from './characters'

const props = withDefaults(
	defineProps<{
		lines: SpokenLine[]
		character: CharacterName
		partner?: string | null
		studentLabel?: string
	}>(),
	{ studentLabel: 'You' },
)

const speakers = computed(() => ({
	tutor: {
		name: props.character,
		color: `var(--ink-${CHARACTERS[props.character].color}-7)`,
	},
	partner: { name: props.partner, color: 'var(--ink-gray-7)' },
	me: { name: props.studentLabel, color: 'var(--ink-teal-7)' },
}))
</script>
