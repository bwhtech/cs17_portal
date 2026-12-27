<template>
	<div role="group" :aria-labelledby="labelId" class="w-full">
		<p :id="labelId" class="mb-1.5 text-sm-medium text-ink-gray-6">{{ label }}</p>
		<div
			:style="{
				'--voice': `var(--ink-${color}-7)`,
				'--voice-soft': `var(--surface-${color}-2)`,
			}"
			class="flex items-center gap-2 rounded-6 border border-outline-gray-1 bg-surface-gray-1 p-2 sm:gap-4 sm:pr-3"
		>
			<div
				v-if="failed"
				class="flex size-11 shrink-0 items-center justify-center rounded-full bg-surface-gray-3 text-ink-gray-6"
			>
				<span class="lucide-volume-off size-5" aria-hidden="true" />
			</div>
			<button
				v-else
				type="button"
				class="play bg-[color:var(--voice)] flex size-11 shrink-0 items-center justify-center rounded-full text-ink-base focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-outline-gray-4 disabled:opacity-50"
				:aria-label="isPlaying ? 'Pause' : 'Play'"
				:disabled="!sound || disabled"
				@click="toggle"
			>
				<span
					v-if="!sound"
					class="lucide-loader-circle size-5 motion-safe:animate-spin"
					aria-hidden="true"
				/>
				<svg
					v-else
					viewBox="0 0 24 24"
					fill="currentColor"
					aria-hidden="true"
					class="size-5"
				>
					<path v-if="isPlaying" d="M5 4h5v16H5zm9 0h5v16h-5z" />
					<path v-else d="M6 4.5q0-2 2-1l13 7.5q1.6 1 0 2L8 20.5q-2 1-2-1Z" />
				</svg>
			</button>

			<template v-if="failed">
				<p class="min-w-0 flex-1 text-p-sm text-ink-gray-7">{{ failure }}</p>
				<Button class="min-h-11 sm:min-h-8" size="md" label="Try again" @click="load" />
			</template>
			<template v-else>
				<div class="waveform relative h-11 min-w-0 flex-1 rounded-2">
					<div
						class="flex h-full items-center gap-px py-1 sm:gap-[3px]"
						aria-hidden="true"
					>
						<span
							v-for="(bar, index) in sound?.bars ?? QUIET"
							:key="index"
							class="min-w-0 flex-1 rounded-full"
							:style="{
								height: `${12 + bar * 88}%`,
								backgroundColor: isPlayed(index)
									? `var(--ink-${color}-5)`
									: 'var(--ink-gray-4)',
							}"
						/>
					</div>
					<input
						type="range"
						class="absolute inset-0 size-full cursor-pointer opacity-0 disabled:cursor-default"
						aria-label="Position"
						min="0"
						:max="sound?.seconds ?? 0"
						step="0.1"
						:value="position"
						:aria-valuetext="clock(position)"
						:disabled="!sound || disabled"
						@input="seek"
					/>
				</div>
				<span class="w-9 shrink-0 text-right text-sm tabular-nums text-ink-gray-6">{{
					clock(isPlaying || position ? position : (sound?.seconds ?? 0))
				}}</span>
				<button
					type="button"
					class="speed h-11 w-12 shrink-0 rounded-4 border border-outline-gray-2 bg-surface-base sm:h-9 text-sm-medium tabular-nums text-ink-gray-7 disabled:opacity-50 hover:bg-surface-gray-3 aria-pressed:bg-[color:var(--voice-soft)] aria-pressed:text-[color:var(--voice)]"
					:aria-label="isSlow ? 'Play at normal speed' : 'Play slowly'"
					:aria-pressed="isSlow"
					:disabled="disabled"
					@click="isSlow = !isSlow"
				>
					{{ isSlow ? '0.75×' : '1×' }}
				</button>
			</template>
		</div>

		<audio
			ref="audio"
			:src="sound?.url"
			@play="isPlaying = true"
			@pause="isPlaying = false"
			@timeupdate="position = audio?.currentTime ?? 0"
			@ended="position = 0"
		/>
	</div>
</template>

<script lang="ts">
/** Two voices at once are only noise, so a new one stops the last. */
let playing: HTMLAudioElement | undefined

export function pauseSound() {
	playing?.pause()
}
</script>

<script setup lang="ts">
import { onBeforeUnmount, ref, shallowRef, useId, useTemplateRef, watch } from 'vue'
import { Button } from 'frappe-ui'
import { loadSound, type Sound } from '@/lib/sound'

const BARS = 80
const QUIET = Array<number>(BARS).fill(0)

const props = withDefaults(
	defineProps<{
		src: string
		label: string
		color?: 'violet' | 'orange' | 'teal'
		/** Shown when the file does not load. */
		failure?: string
		disabled?: boolean
	}>(),
	{ color: 'violet', failure: 'Could not load the sound.' },
)

const emit = defineEmits<{ failed: [failed: boolean] }>()

const labelId = useId()
const audio = useTemplateRef('audio')
const sound = shallowRef<Sound>()
const failed = ref(false)
const isPlaying = ref(false)
const isSlow = ref(false)
const position = ref(0)

watch(() => props.src, load, { immediate: true })
watch(isSlow, setSpeed)
watch(failed, (hasFailed) => emit('failed', hasFailed))
onBeforeUnmount(forget)

async function load() {
	const { src } = props
	forget()
	try {
		const loaded = await loadSound(src, BARS)
		if (src === props.src) sound.value = loaded
		else URL.revokeObjectURL(loaded.url)
	} catch {
		failed.value = src === props.src
	}
}

function toggle() {
	if (!audio.value) return
	if (isPlaying.value) return audio.value.pause()
	if (playing !== audio.value) playing?.pause()
	playing = audio.value
	setSpeed()
	void audio.value.play()
}

function setSpeed() {
	if (audio.value) audio.value.playbackRate = isSlow.value ? 0.75 : 1
}

function seek(event: Event) {
	position.value = Number((event.target as HTMLInputElement).value)
	if (audio.value) audio.value.currentTime = position.value
}

function isPlayed(bar: number): boolean {
	return !!sound.value && position.value > 0 && bar / BARS <= position.value / sound.value.seconds
}

function forget() {
	if (sound.value) URL.revokeObjectURL(sound.value.url)
	sound.value = undefined
	failed.value = false
	position.value = 0
}

function clock(total: number): string {
	const seconds = Math.round(total)
	return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`
}
</script>

<style scoped>
.waveform:has(:focus-visible) {
	outline: 2px solid var(--voice);
	outline-offset: 3px;
}
@media (prefers-reduced-motion: no-preference) {
	.play,
	.speed {
		transition: transform 140ms cubic-bezier(0.23, 1, 0.32, 1);
	}
	.play:active:not(:disabled),
	.speed:active:not(:disabled) {
		transform: scale(0.95);
	}
}
</style>
