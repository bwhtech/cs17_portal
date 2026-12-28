<template>
	<div class="space-y-5">
		<div>
			<p class="text-sm text-ink-gray-6">
				{{ line.has_audio && !isSilent ? 'Listen, then say it' : 'Read it, then say it' }}
			</p>
			<p class="mt-2 text-balance break-words text-3xl-medium text-ink-gray-9">
				{{ line.sentence }}
			</p>
			<p v-if="line.meaning" class="mt-1.5 text-p-lg text-ink-gray-7" lang="hi">
				{{ line.meaning }}
			</p>
		</div>

		<WordChips v-if="line.pieces.length" aria-label="Word by word" :words="line.pieces" />

		<AudioPlayer
			v-if="line.has_audio"
			:src="homeworkAudioUrl(callName, line, 'tutor')"
			:label="`${character}’s voice`"
			:color="CHARACTERS[character].color"
			failure="No sound. Read the line and say it."
			:disabled="isRecording"
			@failed="isSilent = $event"
		/>
		<div v-else>
			<p class="mb-1.5 text-sm-medium text-ink-gray-6">{{ character }}’s voice</p>
			<p
				class="flex min-h-16 items-center gap-3 rounded-6 border border-outline-gray-1 bg-surface-gray-1 px-4 text-p-sm text-ink-gray-6"
			>
				<span
					class="size-5 shrink-0"
					:class="
						isSampleLate
							? 'lucide-volume-off'
							: 'lucide-loader-circle motion-safe:animate-spin'
					"
					aria-hidden="true"
				/>
				{{ isSampleLate ? 'No recording yet.' : 'Getting ready.' }} You can say it now.
			</p>
		</div>

		<!-- One block, so that the next button comes into view with the result. -->
		<div ref="outcome" class="scroll-mb-24 scroll-mt-20 space-y-5">
			<div
				v-if="line.answer !== null && !isRecording"
				:key="line.tries"
				class="cs17-rise space-y-3"
				aria-live="polite"
			>
				<div>
					<p class="flex items-start gap-2 text-p-lg-medium" :class="verdict.look">
						<span
							class="mt-1 size-4.5 shrink-0"
							:class="verdict.icon"
							aria-hidden="true"
						/>
						{{ line.feedback }}
					</p>
					<p class="mt-1 text-p-sm text-ink-gray-7">
						{{ character }} heard:
						{{ line.answer || 'nothing. Speak a little louder.' }}
					</p>
				</div>
				<AudioPlayer
					v-if="line.has_answer_audio"
					:src="homeworkAudioUrl(callName, line, 'student')"
					label="Your voice"
					color="teal"
				/>
			</div>

			<div class="flex items-center gap-x-4">
				<div v-if="isFinished" class="min-w-0 flex-1 sm:flex-none">
					<slot name="next" />
				</div>
				<Button
					v-if="isRecording"
					class="min-h-11 flex-1 sm:min-w-32 sm:flex-none"
					size="lg"
					theme="red"
					variant="solid"
					icon-left="lucide-square"
					label="Stop"
					@click="stop"
				/>
				<Button
					v-else
					class="min-h-11 sm:w-auto sm:min-w-32"
					:class="isFinished ? 'shrink-0' : 'w-full'"
					size="lg"
					:variant="line.is_done ? 'ghost' : quiet ? 'subtle' : 'solid'"
					icon-left="lucide-mic"
					:label="sayLabel"
					:loading="sayLine.loading || isStarting"
					@click="start"
				/>
				<template v-if="isRecording && microphone">
					<RecordingMeter
						:microphone="microphone"
						:seconds="seconds"
						:max-seconds="MAX_SECONDS"
					/>
					<p class="hidden text-p-sm text-ink-gray-7 sm:block">
						Press Stop when you finish.
					</p>
				</template>
			</div>
		</div>
		<ErrorMessage :message="microphoneError || problem" />
	</div>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, useTemplateRef, watch } from 'vue'
import { Button, ErrorMessage, useCall } from 'frappe-ui'
import AudioPlayer, { pauseSound } from '@/components/common/AudioPlayer.vue'
import { useRecorder } from '@/composables/useRecorder'
import { frappeErrorMessage } from '@/lib/frappeError'
import { bringIntoView } from '@/lib/scroll'
import { trySubmit } from '@/lib/trySubmit'
import { CHARACTERS, type CharacterName } from './characters'
import { HOMEWORK_URL, homeworkAudioUrl, type HomeworkLine } from './english'
import RecordingMeter from './RecordingMeter.vue'
import WordChips from './WordChips.vue'

const MAX_SECONDS = 20
/** Most sentences are recorded within a few seconds. */
const SAMPLE_WAIT_MS = 30_000

const props = defineProps<{
	callName: string
	character: CharacterName
	line: HomeworkLine
	quiet?: boolean
}>()
const emit = defineEmits<{ answered: [line: HomeworkLine] }>()
defineSlots<{ next?: () => unknown }>()

const problem = ref('')
const sayLine = useCall<HomeworkLine, { call: string; line: string; recording: string }>({
	url: `${HOMEWORK_URL}.say_line`,
	method: 'POST',
	immediate: false,
})

const {
	isStarting,
	isAsking,
	isRecording,
	seconds,
	microphone,
	error: microphoneError,
	start,
	stop,
} = useRecorder(MAX_SECONDS, send)

// The microphone would hear the player too.
watch(isRecording, (isOn) => isOn && pauseSound())

const isFinished = computed(
	() => props.line.is_done && !isAsking.value && !isRecording.value && !sayLine.loading,
)
const verdict = computed(() => {
	if (props.line.is_right) return { icon: 'lucide-circle-check', look: 'text-ink-green-7' }
	if (props.line.is_done) return { icon: 'lucide-thumbs-up', look: 'text-ink-gray-8' }
	return { icon: 'lucide-rotate-ccw', look: 'text-ink-amber-7' }
})
const sayLabel = computed(() => {
	if (isAsking.value) return 'Allow your microphone'
	if (sayLine.loading) return 'Checking…'
	return props.line.tries ? 'Say it again' : 'Say it'
})

/** The sample did not load. */
const isSilent = ref(false)
const isSampleLate = ref(false)
const sampleWait = setTimeout(() => (isSampleLate.value = true), SAMPLE_WAIT_MS)
onBeforeUnmount(() => clearTimeout(sampleWait))

const outcome = useTemplateRef('outcome')
watch(
	() => props.line.tries,
	() => nextTick(() => bringIntoView(outcome.value)),
)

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
