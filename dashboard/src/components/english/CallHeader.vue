<template>
	<header class="flex items-center justify-between gap-1 px-3 py-4 sm:px-7 sm:py-6">
		<span
			role="timer"
			aria-label="Time in the call"
			class="flex items-center gap-2 text-sm tabular-nums"
			:class="isNearlyOver ? 'font-medium text-ink-amber-8' : 'text-ink-gray-7'"
		>
			<span class="lucide-clock-3 size-4" aria-hidden="true" />
			{{ clock(seconds) }} / {{ clock(maxSeconds) }}
		</span>
		<div class="flex gap-1">
			<Button
				v-for="{ note, label, icon } in NOTES"
				:key="note"
				size="md"
				class="min-h-11 lg:min-h-8"
				:variant="shown.includes(note) ? 'outline' : 'ghost'"
				:icon-left="icon"
				:label="label"
				:aria-pressed="shown.includes(note)"
				@click="toggle(note)"
			/>
		</div>
	</header>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Button } from 'frappe-ui'
import { clock, type CallNote } from './english'

const NOTES = [
	{ note: 'story', label: 'Story', icon: 'lucide-book-open' },
	{ note: 'transcript', label: 'Transcript', icon: 'lucide-message-square-text' },
] as const

const LAST_SECONDS = 30

const props = defineProps<{ seconds: number; maxSeconds: number }>()
const shown = defineModel<CallNote[]>('shown', { required: true })

const isNearlyOver = computed(() => props.seconds >= props.maxSeconds - LAST_SECONDS)

/** Side by side they need a wide screen. On a phone one takes the place of the other. */
function toggle(note: CallNote) {
	const others = shown.value.filter((other) => other !== note)
	if (shown.value.includes(note)) shown.value = others
	else if (window.matchMedia('(min-width: 1024px)').matches) shown.value = [...others, note]
	else shown.value = [note]
}
</script>
