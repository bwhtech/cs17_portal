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
		<!-- The same room, so that no button comes under a finger that goes for another one. -->
		<p
			v-else
			class="flex min-h-11 min-w-36 items-center justify-center gap-2 text-base text-ink-gray-6"
		>
			<span class="lucide-mic-off size-4.5" aria-hidden="true" />Mic off
		</p>
		<!-- Some hung up when the person in the scene said goodbye, before the lesson was over. -->
		<p
			v-if="status === 'live'"
			class="flex min-h-11 min-w-36 items-center justify-center text-base text-ink-gray-6"
		>
			{{ tutorName }} ends the call
		</p>
		<Button
			v-else
			size="lg"
			class="min-h-11 min-w-36"
			theme="red"
			variant="subtle"
			icon-left="lucide-phone-off"
			label="Cancel"
			@click="emit('cancel')"
		/>
	</footer>
</template>

<script setup lang="ts">
import { Button } from 'frappe-ui'
import type { CallStatus } from '@/composables/useEnglishCall'
import type { CharacterName } from './characters'

defineProps<{
	status: CallStatus
	isMuted: boolean
	/** Nobody can talk while the scene changes. */
	isPaused: boolean
	tutorName: CharacterName
}>()
const emit = defineEmits<{ mute: []; cancel: [] }>()
</script>
