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
				:class="{ 'has-notes': notes.length }"
				:style="{
					'--glow': `var(--surface-${partner?.color ?? tutor.color}-2)`,
					'--tutor': `var(--ink-${color}-7)`,
				}"
				class="room fixed inset-0 z-50 flex flex-col bg-surface-base outline-none"
			>
				<CallHeader
					v-model:shown="notes"
					:seconds="seconds"
					:max-seconds="maxMinutes * 60"
				/>

				<main
					class="flex min-h-0 flex-1 flex-col overflow-y-auto overscroll-contain lg:flex-row lg:overflow-hidden"
				>
					<div
						:class="{ 'flex-1': !notes.length }"
						class="stage-area grid w-full shrink-0 grid-cols-1 lg:min-w-0 lg:flex-1 lg:shrink lg:overflow-y-auto"
					>
						<!-- When the same portrait stays, only the rest fades in. -->
						<Transition
							:name="isNewFace ? 'swap' : 'settle'"
							:duration="isNewFace ? undefined : 240"
						>
							<SceneChange
								v-if="sceneChange"
								:key="sceneChange"
								class="layer"
								:partner="partner"
								:tutor-name="scenario.character"
							/>
							<div v-else class="layer flex w-full flex-col items-center">
								<!-- Always there, so that the portrait stands in one place all call long. -->
								<p
									class="role text flex min-h-5 max-w-full items-center gap-2 px-5 text-center text-md text-ink-gray-7 sm:min-h-6 sm:text-lg"
								>
									<template v-if="partner">
										<span
											class="lucide-user-round size-4 shrink-0"
											aria-hidden="true"
										/>
										<span class="min-w-0 text-balance break-words">
											You are:
											<strong class="font-semibold">{{
												partner.student_role
											}}</strong>
										</span>
									</template>
								</p>
								<TutorStage
									:character="scenario.character"
									:partner="partner"
									:helping="isHelping"
									:levels="levels"
									:mood="mood"
								/>
								<div class="text flex justify-center px-5" aria-live="polite">
									<TurnLabel
										:status="status"
										:tutor-name="scenario.character"
										:partner-role="speakingPartner?.role"
										:spoken-text="spokenLine?.text"
										:tutor-is-speaking="tutorIsSpeaking"
										:is-muted="isMuted"
									/>
								</div>
								<div
									ref="words"
									class="words text cs17-scroll-fade w-full max-w-3xl px-5 text-center"
								>
									<template v-if="spokenLine">
										<p
											v-if="spokenLine.who === 'partner'"
											class="mb-1 text-base text-ink-gray-6"
											:class="{ invisible: tutorIsSpeaking }"
										>
											{{ partner?.role }} said
										</p>
										<SpokenCaption
											:key="spokenLine.id"
											:text="spokenLine.text"
											:is-speaking="tutorIsSpeaking"
											:is-to-repeat="spokenLine.who === 'tutor'"
										/>
									</template>
									<p
										v-if="myLine"
										class="my-line mt-4 break-words text-p-lg text-ink-teal-7 sm:text-p-xl"
									>
										<span class="text-ink-gray-6">You said</span> “{{
											myLine.text
										}}”
									</p>
								</div>
							</div>
						</Transition>
					</div>
					<CallNotes
						v-if="notes.length"
						class="notes w-full flex-1 px-4 sm:mx-auto sm:max-w-3xl lg:mx-0 lg:w-96 lg:flex-none lg:overflow-y-auto lg:pb-8 lg:pl-0 lg:pr-7"
						:scenario="scenario"
						:lines="lines"
						:shown="notes"
					/>
				</main>

				<CallControls
					class="controls"
					:status="status"
					:is-muted="isMuted"
					:is-paused="Boolean(sceneChange)"
					@mute="emit('mute')"
					:tutor-name="scenario.character"
					@cancel="emit('cancel')"
				/>
			</div>
		</Transition>
	</Teleport>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, useTemplateRef, watch } from 'vue'
import type { CallStatus, SpokenLine, VoiceLevels } from '@/composables/useEnglishCall'
import type { CallNote, EnglishScenario } from './english'
import { pauseSound } from '@/components/common/AudioPlayer.vue'
import CallControls from './CallControls.vue'
import CallHeader from './CallHeader.vue'
import CallNotes from './CallNotes.vue'
import SpokenCaption from './SpokenCaption.vue'
import SceneChange from './SceneChange.vue'
import TurnLabel from './TurnLabel.vue'
import TutorStage from './TutorStage.vue'
import { CHARACTERS, FRIENDS, type Mood } from './characters'

const props = defineProps<{
	isInScene: boolean
	sceneChange: 'scene' | 'lesson' | null
	status: CallStatus
	scenario: EnglishScenario
	lines: SpokenLine[]
	seconds: number
	maxMinutes: number
	tutorIsSpeaking: boolean
	isMuted: boolean
	levels: () => VoiceLevels
}>()

const emit = defineEmits<{ mute: []; cancel: [] }>()

const notes = ref<CallNote[]>(['story'])

const tutor = computed(() => CHARACTERS[props.scenario.character])
const partner = computed(() => {
	const scene = props.isInScene && props.scenario.scene
	return scene ? { ...scene, ...FRIENDS[scene.look] } : undefined
})
const isHelping = computed(
	() => Boolean(partner.value) && !props.sceneChange && spokenLine.value?.who === 'tutor',
)
const speakingPartner = computed(() => (isHelping.value ? undefined : partner.value))
const color = computed(() => speakingPartner.value?.color ?? tutor.value.color)

/** Follows the turns, not the loudness, so that the face stays calm inside a sentence. */
const mood = computed<Mood>(() => {
	if (props.status !== 'live') return 'asleep'
	return props.tutorIsSpeaking ? 'talking' : 'listening'
})

/** Keep the last sentence for practice, but never carry it across a change of scene. */
const firstLine = ref(0)
const isNewFace = ref(false)
watch(
	() => props.sceneChange,
	(to) => {
		const isTutorShown = spokenLine.value?.who === 'tutor'
		// The tutor may be on the screen already, to help in the scene.
		isNewFace.value = to === 'scene' || (to === 'lesson' && !isTutorShown)
		if (to) firstLine.value = props.lines.length
	},
)
const spokenLine = computed(() =>
	props.lines.findLast((line, i) => i >= firstLine.value && line.who !== 'me'),
)
const myLine = computed(() =>
	props.lines.findLast((line, i) => i >= firstLine.value && line.who === 'me'),
)

const words = useTemplateRef('words')
watch(
	() => spokenLine.value?.id,
	() => words.value?.scrollTo(0, 0),
)

const room = useTemplateRef('room')
/** Gets the keyboard back after the call. */
let opener: Element | null = null
watch(
	() => props.status !== 'idle',
	async (isOpen) => {
		if (isOpen) {
			opener = document.activeElement
			pauseSound()
		}
		setPageInert(isOpen)
		if (isOpen) {
			firstLine.value = 0
			notes.value = ['story']
		}
		await nextTick()
		if (isOpen) room.value?.focus()
		else if (opener instanceof HTMLElement) opener.focus()
	},
)
onBeforeUnmount(() => setPageInert(false))

/** The call covers the page, so the keyboard must not reach what is under it. */
function setPageInert(inert: boolean) {
	document.getElementById('app')!.inert = inert
}
</script>

<style scoped>
/* The talk and the scene change share these sizes, so nothing moves from one to the other. */
.room {
	--notes: 0rem;
	--gap: 1rem;
	--pad: 1rem;
	--portrait: clamp(116px, min(24dvh, 38vw), 220px);
	/* Room for the words from the start, so that nobody jumps when they come. */
	--words: 11.5rem;
	background-image: radial-gradient(
		ellipse at calc(50% - var(--notes) / 2) 20%,
		color-mix(in srgb, var(--glow) 70%, transparent),
		transparent 74%
	);
}
@media (min-width: 640px) {
	.room {
		--gap: 1.5rem;
	}
}
@media (min-width: 1024px) and (min-height: 801px) {
	.room {
		--gap: 2rem;
		--portrait: clamp(13rem, 28dvh, 18rem);
		--words: 9.75rem;
	}
}
@media (max-height: 800px) {
	.room {
		--gap: 12px;
		--pad: 12px;
		--portrait: clamp(92px, 17dvh, 136px);
	}
}
@media (max-height: 700px) {
	.room {
		--gap: 6px;
		--pad: 6px;
		--portrait: 76px;
		--words: 6.5rem;
	}
}
/* The notes stand beside the talk, so its middle is not the middle of the screen. */
@media (min-width: 1024px) {
	.room.has-notes {
		--notes: 24rem;
	}
	.controls {
		margin-right: var(--notes);
	}
}
.settle-leave-active {
	display: none;
}
/* Both stand in one cell, so that one fades into the other. A tall one starts at the top. */
.layer {
	grid-area: 1 / 1;
	place-self: safe center;
	gap: var(--gap);
	padding-block: var(--pad);
}
@media (min-width: 1024px) and (min-height: 801px) {
	/* The talk and its buttons stand as one group in the middle. 30.75rem is all but the portrait. */
	.layer {
		align-self: safe end;
	}
	.controls {
		padding-bottom: clamp(1.5rem, calc((100dvh - 30.75rem - var(--portrait)) / 2), 10rem);
	}
}
.words {
	min-height: var(--words);
}
/* Below this the notes are under the talk, and they alone scroll. */
@media (max-width: 1023px) {
	.stage-area {
		min-height: 54dvh;
	}
	.notes {
		min-height: 9.5rem;
	}
	/* A very long line scrolls here, and does not push the notes off the screen. */
	.words {
		max-height: 30dvh;
		overflow-y: auto;
	}
}
@media (max-height: 800px) {
	.room :deep(header),
	.controls {
		padding-block: 12px;
	}
}
@media (max-height: 700px) {
	.room :deep(header) {
		padding-block: 6px;
	}
	.controls {
		padding-block: 10px 6px;
	}
	.stage-area {
		min-height: 46dvh;
	}
	.words {
		padding-bottom: 8px;
	}
	.room :deep(.role) {
		margin-bottom: 8px;
	}
	.my-line {
		margin-top: 6px;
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
	.swap-enter-active {
		transition: opacity 240ms ease;
	}
	.swap-leave-active {
		transition: opacity 180ms ease;
	}
	.swap-enter-from,
	.swap-leave-to {
		opacity: 0;
	}
	/* The faces cross. Two texts on top of each other do not: the old one goes first. */
	.swap-leave-active :deep(.text) {
		opacity: 0;
		transition: opacity 70ms ease;
	}
	.swap-leave-from :deep(.text) {
		opacity: 1;
	}
	.swap-enter-active :deep(.text) {
		transition: opacity 160ms ease 80ms;
	}
	.settle-enter-active :deep(.text),
	.settle-enter-active :deep(.side) {
		transition: opacity 200ms ease;
	}
	.settle-enter-from :deep(.text),
	.settle-enter-from :deep(.side),
	.swap-enter-from :deep(.text) {
		opacity: 0;
	}
}
</style>
