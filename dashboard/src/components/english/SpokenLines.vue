<template>
	<ul class="space-y-3">
		<li v-for="line in lines" :key="line.id">
			<p class="text-xs text-ink-gray-5">
				{{ names[line.who] }}
			</p>
			<p class="mt-0.5 break-words text-p-base text-ink-gray-8">{{ line.text }}</p>
		</li>
	</ul>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { SpokenLine } from '@/composables/useEnglishCall'
import type { CharacterName } from './characters'

const props = withDefaults(
	defineProps<{
		lines: SpokenLine[]
		character: CharacterName
		partner?: string | null
		studentLabel?: string
	}>(),
	{ studentLabel: 'You' },
)

const names = computed(() => ({
	tutor: props.character,
	partner: props.partner,
	me: props.studentLabel,
}))
</script>
