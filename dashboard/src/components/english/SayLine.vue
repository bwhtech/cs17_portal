<template>
	<div class="space-y-4">
		<div>
			<p class="text-sm text-ink-gray-5">Listen, then say it</p>
			<p class="mt-2 break-words text-3xl-medium text-ink-gray-9">{{ line.sentence }}</p>
			<p v-if="line.meaning" class="mt-1 text-p-base text-ink-gray-6" lang="hi">
				{{ line.meaning }}
			</p>
		</div>

		<ul v-if="line.pieces.length" aria-label="Word by word" class="flex flex-wrap gap-2">
			<li
				v-for="(piece, index) in line.pieces"
				:key="index"
				class="rounded-4 bg-surface-gray-1 px-3 py-2"
			>
				<p class="text-base text-ink-gray-9">{{ piece.text }}</p>
				<p class="mt-1 text-p-base text-ink-gray-6" lang="hi">{{ piece.meaning }}</p>
			</li>
		</ul>

		<AudioPlayer
			v-if="line.has_audio"
			:src="homeworkAudioUrl(callName, line, 'tutor')"
			:label="`Listen to ${character}`"
			:color="CHARACTERS[character].color"
		/>
		<p v-else class="text-p-sm text-ink-gray-5">
			{{ character }} is recording this sentence for you…
		</p>

		<div class="flex flex-wrap items-center gap-3">
			<Button
				v-if="isRecording"
				size="md"
				theme="red"
				variant="solid"
				icon-left="lucide-square"
				label="Stop"
				@click="stop"
			/>
			<Button
				v-else
				size="md"
				:variant="line.is_done ? 'subtle' : 'solid'"
				icon-left="lucide-mic"
				:label="line.tries ? 'Say it again' : 'Say it'"
				:loading="sayLine.loading"
				@click="start"
			/>
			<p v-if="isRecording" class="text-p-sm text-ink-gray-6" aria-live="polite">
				{{ character }} is listening. Press Stop when you finish.
			</p>
		</div>

		<div v-if="line.answer !== null && !isRecording" class="space-y-2" aria-live="polite">
			<p
				class="text-base-medium"
				:class="line.is_done ? 'text-ink-green-7' : 'text-ink-amber-7'"
			>
				{{ line.feedback }}
			</p>
			<p class="text-p-sm text-ink-gray-6">
				{{ character }} heard: {{ line.answer || 'nothing. Speak a little louder.' }}
			</p>
			<AudioPlayer
				v-if="line.has_answer_audio"
				:src="homeworkAudioUrl(callName, line, 'student')"
				label="Listen to yourself"
				color="teal"
			/>
		</div>
		<ErrorMessage :message="microphoneError || problem" />
	</div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Button, ErrorMessage, useCall } from 'frappe-ui'
import AudioPlayer from '@/components/common/AudioPlayer.vue'
import { useRecorder } from '@/composables/useRecorder'
import { frappeErrorMessage } from '@/lib/frappeError'
import { trySubmit } from '@/lib/trySubmit'
import { CHARACTERS, type CharacterName } from './characters'
import { HOMEWORK_URL, homeworkAudioUrl, type HomeworkLine } from './english'

const MAX_SECONDS = 20

const props = defineProps<{ callName: string; character: CharacterName; line: HomeworkLine }>()
const emit = defineEmits<{ answered: [line: HomeworkLine] }>()

const problem = ref('')
const sayLine = useCall<HomeworkLine, { call: string; line: string; recording: string }>({
	url: `${HOMEWORK_URL}.say_line`,
	method: 'POST',
	immediate: false,
})

const { isRecording, error: microphoneError, start, stop } = useRecorder(MAX_SECONDS, send)

async function send(recording: string) {
	problem.value = ''
	const answered = await trySubmit(sayLine, {
		call: props.callName,
		line: props.line.name,
		recording,
	})
	if (answered) return emit('answered', answered)
	problem.value = frappeErrorMessage(sayLine.error, 'Could not send that. Try again.')
}
</script>
