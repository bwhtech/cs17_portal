<template>
	<section class="space-y-3">
		<div class="flex flex-wrap items-center justify-between gap-3">
			<h2 class="text-lg font-semibold text-ink-gray-8">English calls</h2>
			<div v-if="english.data" class="flex items-center gap-2">
				<span v-if="suggestion" class="text-sm text-ink-gray-5">
					Last call sounded like {{ suggestion }}
				</span>
				<Select
					:model-value="level"
					:options="english.data.levels"
					aria-label="English level"
					class="w-24"
					@update:model-value="saveLevel"
				/>
			</div>
		</div>
		<ErrorMessage v-if="failed" message="Could not load this student's English calls." />
		<CallsTable
			v-else
			:calls="english.data?.calls ?? []"
			:loading="english.loading && !english.data"
			:student-name="studentName"
		/>
	</section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { ErrorMessage, Select, toast, useCall } from 'frappe-ui'
import { useLoadFailed } from '@/composables/useLoadFailed'
import { frappeErrorMessage } from '@/lib/frappeError'
import { trySubmit } from '@/lib/trySubmit'
import CallsTable from './CallsTable.vue'
import type { EnglishCallRow } from './english'

const props = defineProps<{ studentId: string; studentName: string }>()

const english = useCall<
	{ level: string; levels: string[]; calls: EnglishCallRow[] },
	{ student: string }
>({
	url: '/api/v2/method/cs17_portal.english_call.get_student_english',
	params: () => ({ student: props.studentId }),
	refetch: true,
})
const failed = useLoadFailed(english)

const level = ref('')
watch(
	() => english.data,
	(data) => (level.value = data?.level ?? ''),
)

const suggestion = computed(() => {
	const suggested = english.data?.calls.find((call) => call.suggested_level)?.suggested_level
	return suggested === level.value ? null : suggested
})

const setLevel = useCall<null, { student: string; level: string }>({
	url: '/api/v2/method/cs17_portal.english_call.set_english_level',
	method: 'POST',
	immediate: false,
})

async function saveLevel(next: unknown) {
	const previous = level.value
	level.value = String(next)
	await trySubmit(setLevel, { student: props.studentId, level: level.value })
	if (!setLevel.error) return toast.success('English level saved')
	level.value = previous
	toast.error(frappeErrorMessage(setLevel.error, 'Could not save the level.'))
}
</script>
