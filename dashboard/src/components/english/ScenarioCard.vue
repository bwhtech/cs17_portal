<template>
	<!-- `clip`, not `hidden`: the invitation inside sticks to the bottom of the page. -->
	<section
		class="overflow-clip rounded-7 border border-outline-gray-1 bg-surface-base"
		:style="tutorColor(tutor.color)"
	>
		<div class="space-y-4 p-5 sm:p-7">
			<div>
				<p class="flex items-center gap-2 text-base-medium text-[color:var(--tutor)]">
					<span class="lucide-book-open size-4" aria-hidden="true" />Today's story
				</p>
				<h2 class="mt-2 break-words text-4xl-semibold text-ink-gray-9">
					{{ scenario.title }}
				</h2>
			</div>
			<!-- Above the story: a long one would push it off a phone's screen. -->
			<AudioPlayer
				v-if="scenario.has_audio"
				:src="storyAudioUrl(scenario.name)"
				label="Listen to the story"
				:color="tutor.color"
			/>
			<StoryText :lines="scenario.story" class="text-p-lg leading-relaxed text-ink-gray-8" />
			<p v-if="english.state === 'open'" class="text-pretty text-p-base text-ink-gray-7">
				Repeat after {{ scenario.character }}, your AI tutor, then talk about the story. You
				can use Hindi if you get stuck.
			</p>
		</div>
		<div v-if="english.state === 'open'" class="strip sticky bottom-0">
			<CallInvite
				class="strip-body border-t border-outline-gray-1"
				:english="english"
				:scenario="scenario"
				:connecting="connecting"
				:error="error"
				@start="emit('start')"
			/>
		</div>
	</section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import AudioPlayer from '@/components/common/AudioPlayer.vue'
import CallInvite from './CallInvite.vue'
import { storyAudioUrl, type EnglishScenario, type MyEnglish } from './english'
import { CHARACTERS, tutorColor } from './characters'
import StoryText from './StoryText.vue'

const props = defineProps<{
	english: MyEnglish
	scenario: EnglishScenario
	connecting: boolean
	error: string
}>()

const emit = defineEmits<{ start: [] }>()

const tutor = computed(() => CHARACTERS[props.scenario.character])
</script>

<style scoped>
/* A shadow only while the story scrolls under it. Older browsers show the line alone. */
.strip {
	container-type: scroll-state;
}
@media (prefers-reduced-motion: no-preference) {
	.strip-body {
		transition:
			background-color 200ms ease,
			box-shadow 200ms ease;
	}
}
@container scroll-state(stuck: bottom) {
	.strip-body {
		box-shadow: 0 -6px 20px color-mix(in srgb, var(--ink-gray-9) 8%, transparent);
	}
}
</style>
