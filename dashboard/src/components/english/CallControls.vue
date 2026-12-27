<template>
	<footer class="controls flex shrink-0 items-center justify-center gap-3 px-4 py-4 sm:py-6">
		<!-- Stays one button while the scene changes, or the keyboard would lose its place. -->
		<Button
			v-if="status === 'live'"
			size="lg"
			class="min-h-11 min-w-36 aria-disabled:pointer-events-none aria-disabled:!text-ink-gray-6"
			:variant="isPaused ? 'ghost' : isMuted ? 'solid' : 'subtle'"
			:icon-left="isPaused || isMuted ? 'lucide-mic-off' : 'lucide-mic'"
			:label="isPaused ? 'Mic paused' : isMuted ? 'Unmute' : 'Mute'"
			:aria-disabled="isPaused || undefined"
			@click="isPaused || emit('mute')"
		/>
		<!-- The same room, so that the red button never moves under a finger. -->
		<p
			v-else
			class="flex min-h-11 min-w-36 items-center justify-center gap-2 text-base text-ink-gray-6"
		>
			<span class="lucide-mic-off size-4.5" aria-hidden="true" />Mic off
		</p>
		<Button
			size="lg"
			class="min-h-11 min-w-36"
			theme="red"
			:variant="status === 'live' ? 'solid' : 'subtle'"
			icon-left="lucide-phone-off"
			:label="status === 'live' ? 'End call' : 'Cancel'"
			@click="emit('end')"
		/>
	</footer>
</template>

<script setup lang="ts">
import { Button } from 'frappe-ui'
import type { CallStatus } from '@/composables/useEnglishCall'

defineProps<{
	status: CallStatus
	isMuted: boolean
	/** Nobody can talk while the scene changes. */
	isPaused: boolean
}>()
const emit = defineEmits<{ mute: []; end: [] }>()
</script>
