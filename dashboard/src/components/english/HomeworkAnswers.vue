<template>
	<ul class="divide-y divide-outline-gray-1 rounded-4 border border-outline-gray-1">
		<li v-for="line in lines" :key="line.name" class="space-y-3 p-4">
			<div class="flex flex-col items-start gap-2 sm:flex-row sm:justify-between sm:gap-3">
				<p class="min-w-0 max-w-full text-p-base-medium text-ink-gray-9">
					{{ line.sentence }}
				</p>
				<Badge class="shrink-0 sm:mt-0.5" v-bind="progress(line)" />
			</div>
			<div v-if="line.answer !== null" class="space-y-1">
				<p class="whitespace-pre-line text-p-base text-ink-gray-7">
					<span class="text-ink-gray-6">{{ heard(line) }}</span>
					{{ line.answer || 'nothing' }}
				</p>
				<p class="whitespace-pre-line text-p-base" :class="feedbackLook(line)">
					{{ line.feedback }}
				</p>
			</div>
			<AudioPlayer
				v-if="line.has_answer_audio"
				:src="homeworkAudioUrl(callName, line, 'student')"
				:label="studentName === 'You' ? 'Your voice' : `${studentName}’s voice`"
				color="teal"
			/>
		</li>
	</ul>
</template>

<script setup lang="ts">
import { Badge } from 'frappe-ui'
import AudioPlayer from '@/components/common/AudioPlayer.vue'
import { homeworkAudioUrl, type HomeworkLine } from './english'

defineProps<{ callName: string; lines: HomeworkLine[]; studentName: string }>()

function progress(line: HomeworkLine) {
	if (line.is_done) return { label: 'Done', theme: 'green' as const }
	if (line.answer !== null) return { label: 'Try again', theme: 'amber' as const }
	return { label: 'Not done yet' }
}

function feedbackLook(line: HomeworkLine) {
	if (line.kind === 'Say' && line.is_right) return 'text-ink-green-7'
	return line.is_done || line.kind === 'Write' ? 'text-ink-gray-7' : 'text-ink-amber-7'
}

const heard = (line: HomeworkLine) => (line.kind === 'Say' ? 'Heard:' : 'Wrote:')
</script>
