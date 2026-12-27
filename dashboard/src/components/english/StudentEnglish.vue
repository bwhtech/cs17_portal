<template>
	<section class="space-y-3">
		<div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
			<h2 class="text-lg font-semibold text-ink-gray-8">English calls</h2>
			<div
				v-if="english.loading && !english.data"
				class="cs17-delay-in flex flex-wrap items-center gap-2"
				aria-hidden="true"
			>
				<Skeleton class="h-4 w-28 rounded-full" />
				<Skeleton class="h-11 w-24 rounded-4 sm:h-8" />
				<div class="w-full sm:hidden"><Skeleton class="h-4 w-40 rounded-full" /></div>
			</div>
			<div
				v-else-if="english.data"
				class="cs17-rise flex flex-wrap items-center gap-x-4 gap-y-2"
			>
				<div class="flex items-center gap-2">
					<span :id="levelId" class="text-sm text-ink-gray-7">Level for next call</span>
					<Select
						:model-value="level"
						:options="english.data.levels"
						:disabled="setLevel.loading"
						:aria-labelledby="levelId"
						size="md"
						class="w-24 max-sm:h-11"
						@update:model-value="saveLevel"
					/>
				</div>
				<span
					v-if="suggestion"
					class="border-outline-gray-2 text-sm text-ink-gray-6 max-sm:w-full sm:border-l sm:pl-4"
				>
					Last call sounded like {{ suggestion }}
				</span>
			</div>
		</div>
		<LoadError
			v-if="failed"
			class="!py-8"
			title="Could not load the English calls"
			:loading="english.loading"
			@retry="english.reload()"
		/>
		<p
			v-else-if="english.data && !english.data.calls.length"
			class="cs17-rise py-3 text-p-base text-ink-gray-6"
		>
			No calls yet. The first one uses this level.
		</p>
		<div v-else :class="english.data && 'cs17-rise'">
			<CallsTable
				:calls="english.data?.calls ?? []"
				:loading="english.loading && !english.data"
				:student-name="studentName"
			/>
		</div>
	</section>
</template>

<script setup lang="ts">
import { computed, ref, useId, watch } from 'vue'
import { Select, Skeleton, toast, useCall } from 'frappe-ui'
import LoadError from '@/components/common/LoadError.vue'
import { useLoadFailed } from '@/composables/useLoadFailed'
import { frappeErrorMessage } from '@/lib/frappeError'
import { trySubmit } from '@/lib/trySubmit'
import CallsTable from './CallsTable.vue'
import { isBeingSaved, type EnglishCallRow } from './english'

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

const levelId = useId()
const level = ref('')
watch(
	() => english.data,
	(data) => (level.value = data?.level ?? ''),
	{ immediate: true },
)

const suggestion = computed(
	() => english.data?.calls.find((call) => !isBeingSaved(call))?.suggested_level,
)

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
