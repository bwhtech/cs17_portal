<template>
	<Teleport to="body">
		<Transition name="zen" appear>
			<div
				v-if="status !== 'idle'"
				ref="room"
				role="dialog"
				aria-modal="true"
				:aria-label="`Call with ${scenario.character}`"
				tabindex="-1"
				:style="{
					'--glow': `var(--surface-${partner?.color ?? tutor.color}-2)`,
					'--tutor': `var(--ink-${color}-7)`,
				}"
				class="room fixed inset-0 z-50 flex flex-col bg-surface-base outline-none"
			>
				<header class="flex items-center justify-between gap-1 px-3 py-4 sm:px-7 sm:py-6">
					<span
						role="timer"
						aria-label="Time in the call"
						class="flex items-center gap-2 text-sm tabular-nums text-ink-gray-7"
					>
						<span class="lucide-clock-3 size-4" aria-hidden="true" />
						{{ clock(seconds) }} / {{ clock(maxMinutes * 60) }}
					</span>
					<div class="flex gap-1">
						<Button
							size="md"
							:variant="showStory ? 'subtle' : 'ghost'"
							icon-left="lucide-book-open"
							label="Story"
							:aria-pressed="showStory"
							@click="showStory = !showStory"
						/>
						<Button
							size="md"
							:variant="showTranscript ? 'subtle' : 'ghost'"
							icon-left="lucide-message-square-text"
							label="Transcript"
							:aria-pressed="showTranscript"
							@click="showTranscript = !showTranscript"
						/>
					</div>
				</header>

				<main
					class="flex min-h-0 flex-1 flex-col items-center overflow-y-auto overscroll-contain"
				>
					<SceneChange
						v-if="sceneChange"
						:key="sceneChange"
						class="my-auto shrink-0"
						:partner="partner"
						:tutor-name="scenario.character"
					/>
					<div
						v-else
						class="dialogue my-auto flex w-full shrink-0 flex-col items-center gap-4 py-4 sm:gap-6"
					>
						<p
							v-if="partner"
							class="flex max-w-full items-center gap-2 px-5 text-center text-md text-ink-teal-7 sm:text-lg"
						>
							<span class="lucide-user-round size-4 shrink-0" aria-hidden="true" />
							<span class="min-w-0 text-balance break-words">
								You are:
								<strong class="font-semibold">{{ partner.student_role }}</strong>
							</span>
						</p>
						<TutorStage
							:character="scenario.character"
							:partner="partner"
							:helping="isHelping"
							:levels="levels"
							:mood="mood"
						/>
						<div class="w-full max-w-3xl space-y-3 px-5 text-center sm:space-y-5">
							<div
								class="flex flex-wrap items-center justify-center gap-x-3 gap-y-1 text-lg-medium"
								aria-live="polite"
							>
								<p
									class="flex min-w-0 items-center gap-2 text-balance break-words"
									:class="turn.color"
								>
									<span
										v-if="turn.icon"
										aria-hidden="true"
										class="size-5 shrink-0"
										:class="turn.icon"
									/>
									{{ turn.label }}
								</p>
							</div>
							<SpokenCaption
								v-if="spokenLine"
								:key="spokenLine.id"
								:text="spokenLine.text"
								:is-speaking="tutorIsSpeaking"
							/>
							<p
								v-if="myLine"
								class="break-words text-center text-p-lg text-ink-teal-7 sm:text-p-2xl"
							>
								<span class="text-ink-gray-6">You said</span> “{{ myLine.text }}”
							</p>
						</div>
					</div>
					<div
						v-if="showStory || showTranscript"
						class="grid w-full shrink-0 max-w-3xl gap-3 px-4 pb-1"
						:class="{ 'md:grid-cols-2': showStory && showTranscript }"
					>
						<section
							v-if="showStory"
							class="notes rounded-7 border border-outline-gray-1 bg-surface-base p-4 sm:px-6 sm:py-5"
						>
							<h2 class="flex items-center gap-2 text-lg-semibold text-ink-gray-9">
								<span
									class="lucide-book-open size-4 shrink-0 text-ink-violet-6"
									aria-hidden="true"
								/>{{ scenario.title }}
							</h2>
							<StoryText
								:lines="scenario.story"
								class="mt-2 text-p-md leading-relaxed text-ink-gray-8"
							/>
						</section>
						<section
							v-if="showTranscript"
							ref="scroller"
							aria-label="Transcript"
							class="max-h-44 overflow-y-auto notes rounded-7 border border-outline-gray-1 bg-surface-base p-4 sm:px-6 sm:py-5"
						>
							<SpokenLines
								v-if="lines.length"
								:lines="lines"
								:partner="scenario.scene?.role"
								:character="scenario.character"
							/>
							<p v-else class="text-p-sm text-ink-gray-5">Nothing said yet.</p>
						</section>
					</div>
				</main>

				<footer class="flex shrink-0 py-4 sm:py-6 items-center justify-center gap-3 px-4">
					<template v-if="status === 'live'">
						<Button
							size="lg"
							class="min-h-11 min-w-28"
							:icon-left="isMuted ? 'lucide-mic-off' : 'lucide-mic'"
							:label="isMuted ? 'Unmute' : 'Mute'"
							@click="emit('mute')"
						/>
						<Button
							size="lg"
							class="min-h-11 min-w-28"
							theme="red"
							variant="solid"
							icon-left="lucide-phone-off"
							label="End call"
							@click="emit('end')"
						/>
					</template>
				</footer>
			</div>
		</Transition>
	</Teleport>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, useTemplateRef, watch } from 'vue'
import { Button } from 'frappe-ui'
import type { SpokenLine, VoiceLevels } from '@/composables/useEnglishCall'
import { clock, type EnglishScenario } from './english'
import SpokenCaption from './SpokenCaption.vue'
import SpokenLines from './SpokenLines.vue'
import StoryText from './StoryText.vue'
import SceneChange from './SceneChange.vue'
import TutorStage from './TutorStage.vue'
import { CHARACTERS, FRIENDS, type Mood } from './characters'

const props = defineProps<{
	isInScene: boolean
	sceneChange: 'scene' | 'lesson' | null
	status: 'idle' | 'connecting' | 'live'
	scenario: EnglishScenario
	lines: SpokenLine[]
	seconds: number
	maxMinutes: number
	tutorIsSpeaking: boolean
	isMuted: boolean
	levels: () => VoiceLevels
}>()

const emit = defineEmits<{ mute: []; end: [] }>()

const showStory = ref(true)
const showTranscript = ref(false)

const tutor = computed(() => CHARACTERS[props.scenario.character])
const partner = computed(() => {
	const scene = props.isInScene && props.scenario.scene
	return scene ? { ...scene, ...FRIENDS[scene.look] } : undefined
})
const isHelping = computed(() => Boolean(partner.value) && spokenLine.value?.who === 'tutor')
const speakingPartner = computed(() => (isHelping.value ? undefined : partner.value))
const color = computed(() => speakingPartner.value?.color ?? tutor.value.color)

/** Follows the turns, not the loudness, so that the face stays calm inside a sentence. */
const mood = computed<Mood>(() => {
	if (props.status === 'connecting') return 'asleep'
	return props.tutorIsSpeaking ? 'talking' : 'listening'
})

const turn = computed(() => {
	if (!spokenLine.value && !firstLine.value)
		return {
			label: `Calling ${props.scenario.character}…`,
			icon: 'lucide-phone-call',
			color: 'text-[color:var(--tutor)]',
		}
	if (!spokenLine.value && !props.tutorIsSpeaking)
		return {
			label: speakingPartner.value?.role ?? props.scenario.character,
			icon: '',
			color: 'text-[color:var(--tutor)]',
		}
	if (props.tutorIsSpeaking)
		return {
			label: `${speakingPartner.value?.role ?? props.scenario.character} is talking`,
			icon: 'lucide-audio-lines',
			color: 'text-[color:var(--tutor)]',
		}
	if (props.isMuted)
		return { label: 'Your microphone is off', icon: 'lucide-mic-off', color: 'text-ink-gray-7' }
	return { label: 'Your turn. Take your time.', icon: 'lucide-mic', color: 'text-ink-teal-7' }
})

/** Keep the last sentence for practice, but never carry it across a change of scene. */
const firstLine = ref(0)
watch(
	() => props.sceneChange,
	(to) => {
		if (to) firstLine.value = props.lines.length
	},
)
const spokenLine = computed(() =>
	props.lines.findLast((line, i) => i >= firstLine.value && line.who !== 'me'),
)
const myLine = computed(() =>
	props.lines.findLast((line, i) => i >= firstLine.value && line.who === 'me'),
)

const room = useTemplateRef('room')
watch(
	() => props.status !== 'idle',
	async (isOpen) => {
		setPageInert(isOpen)
		if (isOpen) {
			firstLine.value = 0
			showStory.value = true
			showTranscript.value = false
		}
		await nextTick()
		room.value?.focus()
	},
)
onBeforeUnmount(() => setPageInert(false))

/** The call covers the page, so the keyboard must not reach what is under it. */
function setPageInert(inert: boolean) {
	document.getElementById('app')!.inert = inert
}

const scroller = useTemplateRef('scroller')
watch([() => props.lines.length, showTranscript], async () => {
	await nextTick()
	scroller.value?.scrollTo({ top: scroller.value.scrollHeight })
})
</script>

<style scoped>
.room {
	background-image: radial-gradient(
		ellipse at 50% 20%,
		color-mix(in srgb, var(--glow) 70%, transparent),
		transparent 74%
	);
}
.notes {
	box-shadow: 0 3px 14px color-mix(in srgb, var(--ink-gray-9) 3%, transparent);
}
@media (max-height: 800px) {
	.room header,
	.room footer,
	.dialogue,
	.notes {
		padding-block: 12px;
	}
	.dialogue {
		gap: 12px;
	}
}
@media (prefers-reduced-motion: no-preference) {
	.zen-enter-active {
		transition: opacity 300ms cubic-bezier(0.23, 1, 0.32, 1);
	}
	.zen-leave-active {
		transition: opacity 200ms cubic-bezier(0.23, 1, 0.32, 1);
	}
	.zen-enter-from,
	.zen-leave-to {
		opacity: 0;
	}
}
</style>
