<template>
	<div class="flex flex-col gap-2">
		<FormLabel label="Voice note" />
		<div class="mt-auto flex items-center gap-3">
			<template v-if="isRecording">
				<Button label="Stop" icon-left="lucide-square" @click="stop" />
				<span
					role="timer"
					aria-label="Recording time"
					class="font-mono text-sm tabular-nums text-ink-gray-8"
				>
					{{ clock(seconds) }} / {{ clock(MAX_SECONDS) }}
				</span>
			</template>
			<template v-else-if="voiceNote">
				<audio :src="voiceNote" controls class="h-8 min-w-0 flex-1" />
				<Button
					variant="ghost"
					icon="lucide-trash-2"
					class="hover:!bg-surface-red-3 hover:!text-ink-red-7"
					aria-label="Delete voice note"
					tooltip="Delete"
					@click="voiceNote = null"
				/>
			</template>
			<Button v-else label="Record" icon-left="lucide-mic" @click="start" />
		</div>
		<p
			v-if="error || microphoneError"
			data-slot="error"
			role="alert"
			class="break-words text-p-sm text-ink-red-5"
		>
			{{ error || microphoneError }}
		</p>
		<p v-else-if="description" class="text-p-xs text-ink-gray-5">{{ description }}</p>
	</div>
</template>

<script setup lang="ts">
import { Button, FormLabel } from 'frappe-ui'
import { useRecorder } from '@/composables/useRecorder'

const MAX_SECONDS = 5 * 60

defineProps<{ error?: string; description?: string }>()

const voiceNote = defineModel<string | null>({ required: true })

const {
	isRecording,
	seconds,
	error: microphoneError,
	start,
	stop,
} = useRecorder(MAX_SECONDS, (recording) => (voiceNote.value = recording))

function clock(total: number): string {
	return `${Math.floor(total / 60)}:${String(total % 60).padStart(2, '0')}`
}

defineExpose({ isRecording })
</script>
