<template>
	<form ref="form" class="space-y-5" @submit.prevent="send">
		<div>
			<p class="text-sm text-ink-gray-6">Write in English. Mistakes are fine.</p>
			<p :id="taskId" class="mt-2 break-words text-p-xl-medium text-ink-gray-9">
				{{ line.sentence }}
			</p>
		</div>
		<!-- 16px: a phone zooms the page into a field with smaller text. -->
		<Textarea
			v-model="text"
			class="!text-p-lg"
			size="lg"
			:aria-labelledby="taskId"
			:rows="4"
			:maxlength="1000"
			placeholder="Write here"
		/>
		<!-- One block, so that the next button comes into view with the result. -->
		<div ref="outcome" class="scroll-mb-24 scroll-mt-20 space-y-5">
			<div
				v-if="line.feedback"
				:key="line.tries"
				class="cs17-rise rounded-4 bg-surface-gray-1 p-4"
				aria-live="polite"
			>
				<p class="flex items-center gap-2 text-lg-medium" :class="verdict.look">
					<span
						v-if="verdict.icon"
						class="size-4.5 shrink-0"
						:class="verdict.icon"
						aria-hidden="true"
					/>
					{{ verdict.title }}
				</p>
				<p class="mt-2 whitespace-pre-line text-p-base text-ink-gray-8">
					{{ line.feedback }}
				</p>
				<p
					v-if="isChecked && !line.is_done"
					class="mt-2 text-p-base-medium text-ink-gray-8"
				>
					Change your text, then check it again.
				</p>
			</div>
			<slot v-if="line.is_done && isChecked" name="next" />
			<Button
				v-else
				type="submit"
				class="min-h-11 w-full sm:w-auto sm:min-w-32"
				size="lg"
				:variant="quiet ? 'subtle' : 'solid'"
				:label="checkLabel"
				:loading="writeLine.loading"
				:disabled="isChecked"
			/>
		</div>
		<ErrorMessage :message="problem" />
	</form>
</template>

<script setup lang="ts">
import { computed, nextTick, ref, useId, useTemplateRef, watch } from 'vue'
import { Button, ErrorMessage, Textarea, useCall } from 'frappe-ui'
import { frappeErrorMessage } from '@/lib/frappeError'
import { bringIntoView } from '@/lib/scroll'
import { trySubmit } from '@/lib/trySubmit'
import type { CharacterName } from './characters'
import { HOMEWORK_URL, type HomeworkLine } from './english'

const props = defineProps<{
	callName: string
	character: CharacterName
	line: HomeworkLine
	quiet?: boolean
}>()
const emit = defineEmits<{ answered: [line: HomeworkLine] }>()
defineSlots<{ next?: () => unknown }>()

const taskId = useId()
const text = ref(props.line.answer ?? '')
const problem = ref('')
watch(text, () => (problem.value = ''))
const writeLine = useCall<HomeworkLine, { call: string; line: string; text: string }>({
	url: `${HOMEWORK_URL}.write_line`,
	method: 'POST',
	immediate: false,
})

const isChecked = computed(
	() => props.line.tries > 0 && text.value.trim() === props.line.answer?.trim(),
)
const checkLabel = computed(() => {
	if (writeLine.loading) return 'Checking…'
	return props.line.tries ? 'Check it again' : 'Check my writing'
})

/** The words about the last text stay while the student works on the next one. */
const verdict = computed(() => {
	if (!isChecked.value)
		return {
			title: `${props.character} read your last text`,
			icon: '',
			look: 'text-ink-gray-7',
		}
	return props.line.is_done
		? { title: 'Well written!', icon: 'lucide-circle-check', look: 'text-ink-green-7' }
		: { title: 'Try once more', icon: 'lucide-rotate-ccw', look: 'text-ink-amber-7' }
})

const form = useTemplateRef('form')
const outcome = useTemplateRef('outcome')
watch(
	() => props.line.tries,
	() => nextTick(() => bringIntoView(outcome.value)),
)

async function send() {
	problem.value = ''
	if (!text.value.trim()) {
		problem.value = 'Write your sentences first.'
		form.value?.querySelector('textarea')?.focus()
		return
	}
	const answered = await trySubmit(writeLine, {
		call: props.callName,
		line: props.line.name,
		text: text.value,
	})
	if (answered) return emit('answered', answered)
	problem.value = frappeErrorMessage(writeLine.error, 'Could not send that. Try again.')
}
</script>
