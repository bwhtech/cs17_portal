<template>
	<div class="invite p-4 sm:px-7 sm:py-5" :style="{ '--tint': `var(--surface-${invite.tint})` }">
		<div class="flex items-center gap-3 sm:gap-5">
			<component
				:is="CHARACTERS[scenario.character].avatar"
				:mood="invite.mood"
				shadow
				class="w-12 shrink-0 sm:w-20"
			/>
			<div
				:key="invite.title"
				class="cs17-rise min-w-0 flex-1"
				:role="problem ? 'alert' : undefined"
			>
				<h3 class="text-balance text-lg-semibold text-ink-gray-9">{{ invite.title }}</h3>
				<p v-if="invite.detail" class="mt-1 text-p-sm text-ink-gray-7">
					{{ invite.detail }}
				</p>
			</div>
			<Button
				v-if="english.state === 'open'"
				class="min-h-11 shrink-0 sm:min-w-36"
				variant="solid"
				size="lg"
				icon-left="lucide-phone"
				:label="problem ? 'Call again' : `Call ${scenario.character}`"
				:loading="connecting"
				@click="emit('start')"
			/>
		</div>
	</div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Button } from 'frappe-ui'
import type { EnglishScenario, MyEnglish } from './english'
import { CHARACTERS, type Mood } from './characters'

interface Invite {
	title: string
	detail: string
	mood: Mood
	tint: 'teal-2' | 'gray-2' | 'amber-2'
}

const props = defineProps<{
	english: MyEnglish
	scenario: EnglishScenario
	isReviewComing?: boolean
	connecting?: boolean
	error?: string
}>()

const emit = defineEmits<{ start: [] }>()

const problem = computed(() => (props.english.state === 'open' && props.error) || '')

const invite = computed<Invite>(() => {
	const { state, opens_at, closes_at, max_minutes } = props.english
	if (problem.value) {
		// The first sentence says what went wrong, and the rest what to do.
		const [title, ...detail] = problem.value.split(/(?<=[.!?])\s+/)
		return { title, detail: detail.join(' '), mood: 'listening', tint: 'gray-2' }
	}
	if (state === 'done')
		return {
			title: 'You finished your call for today',
			detail: props.isReviewComing ? 'Your review is getting ready.' : 'Well done!',
			mood: 'happy',
			tint: 'teal-2',
		}
	if (state === 'too_many_tries')
		return {
			title: 'Your calls did not go through today',
			detail: 'Tell your teacher, and try again tomorrow.',
			mood: 'listening',
			tint: 'amber-2',
		}
	if (state === 'closed')
		return {
			title: 'Calls are closed now',
			detail: `You can call between ${opens_at} and ${closes_at}.`,
			mood: 'asleep',
			tint: 'gray-2',
		}
	return {
		title: props.scenario.character,
		detail: `AI tutor · ${max_minutes} min`,
		mood: 'happy',
		tint: 'teal-2',
	}
})
</script>

<style scoped>
.invite {
	background-color: color-mix(in srgb, var(--tint) 45%, var(--surface-base));
}
@media (prefers-reduced-motion: no-preference) {
	.invite {
		transition: background-color 200ms ease;
	}
}
</style>
