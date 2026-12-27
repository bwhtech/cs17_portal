<template>
	<Dialog v-model:open="open" :title="call.data?.scenario ?? 'English call'" size="2xl">
		<ErrorMessage v-if="failed" message="Could not load this call." />
		<div v-else-if="!call.data" class="cs17-delay-in space-y-3">
			<Skeleton class="h-10 w-full rounded-2" />
			<Skeleton class="h-40 w-full rounded-2" />
		</div>
		<div v-else class="space-y-6">
			<p class="text-sm text-ink-gray-5">
				{{ formatDateTime(call.data.started_at) }} · {{ clock(call.data.duration ?? 0) }} ·
				Level {{ call.data.level }}
			</p>

			<div v-if="call.data.concern" class="rounded-3 bg-surface-red-2 p-3" role="alert">
				<p class="text-base-medium text-ink-red-7">Talk to this student today</p>
				<p class="mt-1 text-p-sm text-ink-gray-8">{{ call.data.concern }}</p>
			</div>

			<AudioPlayer
				v-if="call.data.has_recording"
				:src="recordingUrl(call.data.name)"
				label="Recording of the call"
			/>

			<section v-if="call.data.praise">
				<h3 class="text-base-medium text-ink-gray-8">Went well</h3>
				<p class="mt-1 text-p-base text-ink-gray-7">{{ call.data.praise }}</p>
			</section>

			<section v-if="call.data.corrections.length">
				<h3 class="text-base-medium text-ink-gray-8">Try it this way</h3>
				<ul class="mt-2 space-y-3">
					<li v-for="row in call.data.corrections" :key="row.said">
						<p class="text-p-sm text-ink-gray-5">Said: {{ row.said }}</p>
						<p class="text-p-base text-ink-gray-9">{{ row.better }}</p>
						<p class="text-p-sm text-ink-gray-6">{{ row.why }}</p>
					</li>
				</ul>
			</section>

			<section v-if="call.data.words.length">
				<h3 class="text-base-medium text-ink-gray-8">Words to keep</h3>
				<dl class="mt-2 grid grid-cols-1 gap-x-6 gap-y-1 sm:grid-cols-2">
					<div
						v-for="row in call.data.words"
						:key="row.word"
						class="flex gap-2 text-p-base"
					>
						<dt class="text-ink-gray-9">{{ row.word }}</dt>
						<dd class="text-ink-gray-6" lang="hi">{{ row.meaning }}</dd>
					</div>
				</dl>
			</section>

			<section v-if="call.data.homework.length">
				<h3 class="text-base-medium text-ink-gray-8">Homework</h3>
				<ul class="mt-2 space-y-4">
					<li v-for="line in call.data.homework" :key="line.name" class="space-y-1">
						<p class="text-p-base text-ink-gray-9">
							{{ line.kind === 'Say' ? 'Say' : 'Write' }}: {{ line.sentence }}
						</p>
						<p v-if="!line.answer" class="text-p-sm text-ink-gray-5">Not done yet</p>
						<template v-else>
							<p class="whitespace-pre-line text-p-sm text-ink-gray-7">
								{{ line.kind === 'Say' ? 'Heard' : 'Wrote' }}: {{ line.answer }}
							</p>
							<p class="whitespace-pre-line text-p-sm text-ink-gray-6">
								{{ line.feedback }}
							</p>
						</template>
						<AudioPlayer
							v-if="line.has_answer_audio"
							:src="homeworkAudioUrl(call.data.name, line, 'student')"
							:label="`Answer for: ${line.sentence}`"
							color="teal"
						/>
					</li>
				</ul>
			</section>

			<CollapsibleSection label="Everything you both said" :count="lines.length">
				<p class="mb-3 text-p-xs text-ink-gray-5">
					Written down by a computer, so some words can be wrong. The recording is right.
				</p>
				<SpokenLines
					:lines="lines"
					:character="call.data.character"
					:partner="call.data.partner"
					:student-label="studentName"
				/>
			</CollapsibleSection>
		</div>
	</Dialog>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Dialog, ErrorMessage, Skeleton, useCall } from 'frappe-ui'
import type { SpokenLine } from '@/composables/useEnglishCall'
import { useLoadFailed } from '@/composables/useLoadFailed'
import { formatDateTime } from '@/lib/dates'
import { clock, homeworkAudioUrl, recordingUrl, type EnglishCallDetail } from './english'
import CollapsibleSection from '@/components/common/CollapsibleSection.vue'
import AudioPlayer from '@/components/common/AudioPlayer.vue'
import SpokenLines from './SpokenLines.vue'

const props = withDefaults(defineProps<{ callName: string; studentName?: string }>(), {
	studentName: 'You',
})
const open = defineModel<boolean>('open', { required: true })

const call = useCall<EnglishCallDetail, { call: string }>({
	url: '/api/v2/method/cs17_portal.english_call.get_call',
	params: () => ({ call: props.callName }),
	refetch: true,
})
const failed = useLoadFailed(call)

const lines = computed<SpokenLine[]>(() =>
	(call.data?.transcript ?? []).map((turn, id) => ({
		id,
		who: turn.role === 'user' ? 'me' : turn.is_partner ? 'partner' : 'tutor',
		text: turn.text,
	})),
)
</script>
