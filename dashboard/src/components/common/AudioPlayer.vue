<template>
	<div
		role="group"
		:aria-label="label"
		class="flex w-full items-center gap-2 rounded-6 border border-outline-gray-1 bg-surface-gray-1 p-2.5 sm:gap-4 sm:pr-4"
	>
		<button
			type="button"
			class="play flex size-10 shrink-0 items-center justify-center rounded-full text-ink-base focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-outline-gray-4 disabled:opacity-50"
			:style="{ backgroundColor: `var(--ink-${color}-7)` }"
			:aria-label="isPlaying ? 'Pause' : 'Play'"
			:disabled="!sound"
			@click="toggle"
		>
			<span
				v-if="!sound && !failed"
				class="lucide-loader-circle size-5 motion-safe:animate-spin"
				aria-hidden="true"
			/>
			<svg v-else viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" class="size-5">
				<path v-if="isPlaying" d="M5 4h5v16H5zm9 0h5v16h-5z" />
				<path v-else d="M6 4.5q0-2 2-1l13 7.5q1.6 1 0 2L8 20.5q-2 1-2-1Z" />
			</svg>
		</button>

		<p v-if="failed" class="text-p-sm text-ink-gray-6">Could not load this recording.</p>
		<template v-else>
			<div class="waveform relative h-9 min-w-0 flex-1 rounded-2">
				<div class="flex h-full items-center gap-px sm:gap-[3px]" aria-hidden="true">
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
					class="absolute inset-0 size-full cursor-pointer opacity-0"
					aria-label="Position"
					min="0"
					:max="sound?.seconds ?? 0"
					step="0.1"
					:value="position"
					:aria-valuetext="clock(position)"
					:disabled="!sound"
					@input="seek"
				/>
			</div>
			<span class="w-9 shrink-0 text-right text-sm tabular-nums text-ink-gray-6">{{
				clock(isPlaying || position ? position : (sound?.seconds ?? 0))
			}}</span>
			<button
				type="button"
				class="w-12 shrink-0 rounded-4 border border-outline-gray-1 bg-surface-base py-2 text-sm-medium tabular-nums text-ink-gray-7 hover:bg-surface-gray-3 aria-pressed:bg-surface-violet-2 aria-pressed:text-ink-violet-7"
				:aria-label="isSlow ? 'Play at normal speed' : 'Play slowly'"
				:aria-pressed="isSlow"
				@click="isSlow = !isSlow"
			>
				{{ isSlow ? '0.75×' : '1×' }}
			</button>
		</template>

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
</script>

<script setup lang="ts">
import { onBeforeUnmount, ref, shallowRef, useTemplateRef, watch } from 'vue'
import { loadSound, type Sound } from '@/lib/sound'

const BARS = 80
const QUIET = Array<number>(BARS).fill(0)

const props = withDefaults(
	defineProps<{ src: string; label: string; color?: 'violet' | 'orange' | 'teal' }>(),
	{ color: 'violet' },
)

const audio = useTemplateRef('audio')
const sound = shallowRef<Sound>()
const failed = ref(false)
const isPlaying = ref(false)
const isSlow = ref(false)
const position = ref(0)

watch(
	() => props.src,
	async (src) => {
		forget()
		try {
			const loaded = await loadSound(src, BARS)
			if (src === props.src) sound.value = loaded
			else URL.revokeObjectURL(loaded.url)
		} catch {
			failed.value = src === props.src
		}
	},
	{ immediate: true },
)
watch(isSlow, setSpeed)
onBeforeUnmount(forget)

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
	outline: 2px solid var(--ink-violet-6);
	outline-offset: 3px;
}
@media (prefers-reduced-motion: no-preference) {
	.play {
		transition: transform 140ms cubic-bezier(0.23, 1, 0.32, 1);
	}
	.play:active:not(:disabled) {
		transform: scale(0.94);
	}
}
</style>
