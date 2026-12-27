<template>
	<p
		class="text-balance text-center text-[1.625rem] leading-[1.42] font-medium text-ink-gray-9 sm:text-[clamp(1.75rem,4dvh,2.25rem)]"
	>
		<span class="sr-only">{{ text }}</span>
		<span
			v-for="(word, index) in words"
			:key="index"
			aria-hidden="true"
			class="word mx-[0.12em] max-w-full break-words"
			:class="{ 'is-said': !isSpeaking }"
			:style="{ animationDelay: `${index * MS_A_WORD}ms` }"
		>
			{{ word }}
		</span>
	</p>
</template>

<script setup lang="ts">
import { computed } from 'vue'

/** About as fast as the tutor talks to a beginner. */
const MS_A_WORD = 330

const props = defineProps<{ text: string; isSpeaking: boolean }>()

const words = computed(() => props.text.split(/\s+/).filter(Boolean))
</script>

<style scoped>
.word {
	display: inline-block;
	animation: say 350ms cubic-bezier(0.23, 1, 0.32, 1) backwards;
}
.word.is-said {
	animation: none;
}
@keyframes say {
	from {
		opacity: 0.86;
		color: var(--tutor);
		transform: translateY(0.16em);
	}
	60% {
		color: var(--tutor);
		transform: translateY(-0.04em);
	}
}
@media (prefers-reduced-motion: reduce) {
	.word {
		animation: none;
	}
}
</style>
