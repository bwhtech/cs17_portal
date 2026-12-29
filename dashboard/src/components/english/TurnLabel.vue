<template>
	<p
		class="flex min-h-10 min-w-0 items-center gap-2 text-balance break-words rounded-full px-4 text-center text-lg-medium"
		:class="turn.look"
	>
		<span v-if="turn.icon" aria-hidden="true" class="size-5 shrink-0" :class="turn.icon" />
		{{ turn.label }}
	</p>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { CallStatus } from '@/composables/useEnglishCall'
import type { CharacterName } from './characters'
import { asksToRepeat } from './spokenText'

/** Says whose turn it is, and what the student can do now. */
const props = defineProps<{
	status: CallStatus
	tutorName: CharacterName
	/** Only while the person in the scene has the talk. */
	partnerRole?: string
	/** The last thing said to the student. */
	spokenText?: string
	tutorIsSpeaking: boolean
	isMuted: boolean
}>()

const TALKING = 'text-[color:var(--tutor)]'
const NEEDS_YOU = 'bg-surface-amber-2 text-ink-amber-8'

const speaker = computed(() => props.partnerRole ?? props.tutorName)

/** An answer in the scene is the student's own words, not the sentence on the screen. */
const yourTurn = computed(() => {
	if (props.partnerRole) return 'Your turn to reply'
	return asksToRepeat(props.spokenText ?? '')
		? 'Your turn. Repeat it.'
		: 'Your turn. Take your time.'
})

const turn = computed(() => {
	if (props.status === 'asking')
		return { label: 'Allow your microphone to start', icon: 'lucide-mic', look: NEEDS_YOU }
	if (props.status !== 'live')
		return { label: `Calling ${props.tutorName}…`, icon: 'lucide-phone-call', look: TALKING }
	if (props.tutorIsSpeaking)
		return { label: `${speaker.value} is talking`, icon: 'lucide-audio-lines', look: TALKING }
	if (props.spokenText === undefined)
		return { label: `Listen to ${speaker.value}`, icon: 'lucide-audio-lines', look: TALKING }
	if (props.isMuted)
		return { label: 'Press Unmute to speak', icon: 'lucide-mic-off', look: NEEDS_YOU }
	return { label: yourTurn.value, icon: 'lucide-mic', look: 'bg-surface-teal-2 text-ink-teal-8' }
})
</script>
