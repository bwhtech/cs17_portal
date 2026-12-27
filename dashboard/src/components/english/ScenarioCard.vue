<template>
	<section class="overflow-hidden rounded-7 border border-outline-gray-1 bg-surface-base">
		<div class="space-y-4 p-5 sm:p-7">
			<div>
				<p class="flex items-center gap-2 text-base-medium text-ink-violet-7">
					<span class="lucide-book-open size-4" aria-hidden="true" />Today's story
				</p>
				<h2 class="mt-2 break-words text-4xl-semibold text-ink-gray-9">
					{{ scenario.title }}
				</h2>
			</div>
			<StoryText :lines="scenario.story" class="text-p-lg leading-relaxed text-ink-gray-8" />
			<AudioPlayer
				v-if="scenario.has_audio"
				:src="storyAudioUrl(scenario.name)"
				label="Listen to the story"
				:color="tutor.color"
			/>
		</div>
		<div class="invite border-t border-outline-gray-1 p-5 sm:px-7 sm:py-6">
			<div
				v-if="english.state === 'open'"
				class="grid grid-cols-[64px_1fr] items-center gap-4 sm:grid-cols-[112px_1fr_auto] sm:gap-x-6 sm:gap-y-1"
			>
				<component :is="tutor.avatar" mood="happy" shadow class="w-full sm:row-span-2" />
				<div>
					<h3 class="text-lg-semibold text-ink-gray-9">
						Talk with {{ scenario.character }}
					</h3>
					<p class="mt-1 text-sm text-ink-gray-6">
						{{ scenario.character }} is an AI, not a person.
					</p>
				</div>
				<p class="col-span-2 text-p-base text-ink-gray-7 sm:col-span-1">
					{{ instructions }}
				</p>
				<div
					class="col-span-2 flex flex-col items-center gap-2 sm:col-span-1 sm:col-start-3 sm:row-span-2 sm:row-start-1"
				>
					<Button
						class="w-full min-w-32 min-h-11"
						variant="solid"
						size="lg"
						icon-left="lucide-phone"
						:label="`Call ${scenario.character}`"
						:loading="connecting"
						@click="emit('start')"
					/>
					<p class="text-sm text-ink-gray-6">Up to {{ english.max_minutes }} minutes</p>
				</div>
			</div>
			<p v-else class="text-p-base text-ink-gray-7">{{ closedMessage }}</p>
			<ErrorMessage :message="error" />
		</div>
	</section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Button, ErrorMessage } from 'frappe-ui'
import AudioPlayer from '@/components/common/AudioPlayer.vue'
import { storyAudioUrl, type EnglishScenario, type MyEnglish } from './english'
import { CHARACTERS } from './characters'
import StoryText from './StoryText.vue'

const props = defineProps<{
	english: MyEnglish
	scenario: EnglishScenario
	connecting: boolean
	error: string
}>()

const emit = defineEmits<{ start: [] }>()

const tutor = computed(() => CHARACTERS[props.scenario.character])
const instructions = computed(
	() =>
		`Read and listen first. On the call, repeat after ${props.scenario.character}. If you get stuck, say it in Hindi. ${tutor.value.pronoun}’ll help you build the sentence word by word. You can ask what any word means.`,
)

const closedMessage = computed(() => {
	if (props.english.state === 'done') return 'You finished your call for today. Well done!'
	if (props.english.state === 'too_many_tries')
		return 'Your calls did not go through today. Tell your teacher, and try again tomorrow.'
	return `Calls are open from ${props.english.opens_at} to ${props.english.closes_at}.`
})
</script>
<style scoped>
.invite {
	background: color-mix(in srgb, var(--surface-teal-2) 45%, transparent);
}
</style>
