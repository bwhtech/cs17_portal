<template>
	<section
		v-if="lines.length"
		class="space-y-4 rounded-7 border border-outline-gray-1 bg-surface-base p-5 sm:p-7"
	>
		<div class="flex items-baseline justify-between gap-3">
			<h2 class="flex items-center gap-2 text-lg-semibold text-ink-gray-9">
				<span class="lucide-notebook-pen size-5 text-ink-violet-6" aria-hidden="true" />Your
				homework
			</h2>
			<p class="text-sm tabular-nums text-ink-gray-6">
				{{ doneCount }} of {{ lines.length }} done
			</p>
		</div>

		<div class="flex gap-1" aria-hidden="true">
			<div
				v-for="line in lines"
				:key="line.name"
				class="h-1 flex-1 rounded-full"
				:class="
					line.is_done
						? 'bg-surface-teal-6'
						: line === current
							? 'bg-surface-violet-5'
							: 'bg-surface-gray-2'
				"
			/>
		</div>
		<template v-if="current && call.data">
			<SayLine
				v-if="current.kind === 'Say'"
				:key="current.name"
				:call-name="callName"
				:character="call.data.character"
				:line="current"
				@answered="save"
			/>
			<WriteLine
				v-else
				:key="current.name"
				:call-name="callName"
				:character="call.data.character"
				:line="current"
				@answered="save"
			/>
			<div class="flex justify-between gap-2 border-t border-outline-gray-1 pt-4">
				<Button label="Back" :disabled="position === 0" @click="position -= 1" />
				<Button
					:variant="current.is_done ? 'solid' : 'subtle'"
					:label="position === lines.length - 1 ? 'Finish' : 'Next'"
					:disabled="!current.is_done"
					@click="position += 1"
				/>
			</div>
		</template>
		<div v-else class="flex flex-wrap items-center justify-between gap-3">
			<p class="text-p-base text-ink-gray-7">
				All done. You will use these sentences again in your next call.
			</p>
			<Button label="Practise again" icon-left="lucide-rotate-ccw" @click="position = 0" />
		</div>
	</section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { Button, useCall } from 'frappe-ui'
import { usePolling } from '@/composables/usePolling'
import type { EnglishCallDetail, HomeworkLine } from './english'
import SayLine from './SayLine.vue'
import WriteLine from './WriteLine.vue'

const AUDIO_POLL_MS = 4000

const props = defineProps<{ callName: string }>()
const emit = defineEmits<{ done: [] }>()

const call = useCall<EnglishCallDetail, { call: string }>({
	url: '/api/v2/method/cs17_portal.english_call.get_call',
	params: () => ({ call: props.callName }),
})

const lines = ref<HomeworkLine[]>([])
const position = ref(0)
const current = computed<HomeworkLine | undefined>(() => lines.value[position.value])
const doneCount = computed(() => lines.value.filter((line) => line.is_done).length)

watch(
	() => call.data,
	(data, previous) => {
		if (!data) return
		lines.value = data.homework
		if (previous) return
		const next = lines.value.findIndex((line) => !line.is_done)
		position.value = next === -1 ? lines.value.length : next
	},
	{ immediate: true },
)

// The tutor's voice for the sentences is made just after the homework itself.
usePolling(() => {
	if (lines.value.some((line) => line.kind === 'Say' && !line.has_audio)) call.reload()
}, AUDIO_POLL_MS)

function save(answered: HomeworkLine) {
	lines.value = lines.value.map((line) => (line.name === answered.name ? answered : line))
	if (answered.is_done) emit('done')
}
</script>
