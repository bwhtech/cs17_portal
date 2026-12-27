<template>
	<form class="space-y-4" @submit.prevent="send">
		<Textarea
			v-model="text"
			:label="line.sentence"
			:rows="4"
			:maxlength="1000"
			placeholder="Write in English. Mistakes are fine."
		/>
		<Button
			type="submit"
			size="md"
			:variant="line.is_done ? 'subtle' : 'solid'"
			label="Check my writing"
			:loading="writeLine.loading"
			:disabled="!text.trim()"
		/>
		<div v-if="line.feedback" class="rounded-3 bg-surface-gray-1 p-4" aria-live="polite">
			<p class="text-sm text-ink-gray-5">{{ character }} says</p>
			<p class="mt-1 whitespace-pre-line text-p-base text-ink-gray-8">{{ line.feedback }}</p>
		</div>
		<ErrorMessage :message="problem" />
	</form>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Button, ErrorMessage, Textarea, useCall } from 'frappe-ui'
import { frappeErrorMessage } from '@/lib/frappeError'
import { trySubmit } from '@/lib/trySubmit'
import type { CharacterName } from './characters'
import { HOMEWORK_URL, type HomeworkLine } from './english'

const props = defineProps<{ callName: string; character: CharacterName; line: HomeworkLine }>()
const emit = defineEmits<{ answered: [line: HomeworkLine] }>()

const text = ref(props.line.answer ?? '')
const problem = ref('')
const writeLine = useCall<HomeworkLine, { call: string; line: string; text: string }>({
	url: `${HOMEWORK_URL}.write_line`,
	method: 'POST',
	immediate: false,
})

async function send() {
	problem.value = ''
	const answered = await trySubmit(writeLine, {
		call: props.callName,
		line: props.line.name,
		text: text.value,
	})
	if (answered) return emit('answered', answered)
	problem.value = frappeErrorMessage(writeLine.error, 'Could not send that. Try again.')
}
</script>
