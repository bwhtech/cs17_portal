<template>
	<p class="text-balance text-center font-medium">
		<span class="sr-only">{{ text }}</span>
		<span
			v-for="part in parts"
			:key="part.start"
			aria-hidden="true"
			class="block"
			:class="part.look"
		>
			<span
				v-for="(word, index) in part.words"
				:key="index"
				class="word mx-[0.12em] max-w-full break-words"
				:class="{ 'is-said': !isSpeaking }"
				:style="{ animationDelay: `${(part.start + index) * MS_A_WORD}ms` }"
			>
				{{ word }}
			</span>
		</span>
	</p>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { splitLead } from './spokenText'

/** About as fast as the tutor talks to a beginner. */
const MS_A_WORD = 330

const LEAD = 'mb-2 text-p-xl text-ink-gray-7 sm:text-p-2xl'
const LARGE = 'text-[1.625rem] leading-[1.42] text-ink-gray-9 sm:text-[clamp(1.75rem,4dvh,2.25rem)]'
const TO_ANSWER = 'text-p-2xl text-ink-gray-9 sm:text-[1.625rem] sm:leading-[1.42]'

const props = defineProps<{
	text: string
	isSpeaking: boolean
	/** Largest, because the student reads it aloud. */
	isToRepeat: boolean
}>()

const parts = computed(() => {
	if (!props.isToRepeat) return [{ words: wordsOf(props.text), start: 0, look: TO_ANSWER }]
	const { lead, sentence } = splitLead(props.text)
	const leadWords = wordsOf(lead)
	const main = { words: wordsOf(sentence), start: leadWords.length, look: LARGE }
	return leadWords.length ? [{ words: leadWords, start: 0, look: LEAD }, main] : [main]
})

function wordsOf(text: string): string[] {
	return text.split(/\s+/).filter(Boolean)
}
</script>

<style scoped>
.word {
	display: inline-block;
	animation: say 350ms cubic-bezier(0.23, 1, 0.32, 1) backwards;
}
.word.is-said {
	animation: none;
}
/* The words still to come are quiet, and the one being said has the speaker's colour. */
@keyframes say {
	from {
		color: var(--ink-gray-7);
	}
	50% {
		color: var(--tutor);
	}
}
@media (prefers-reduced-motion: reduce) {
	.word {
		animation: none;
	}
}
</style>
