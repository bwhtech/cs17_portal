<template>
	<PanelLayout title="English calls">
		<div class="pt-6">
			<div
				v-if="!hours.data && !failed"
				class="cs17-delay-in max-w-md space-y-6"
				aria-hidden="true"
			>
				<div class="space-y-2">
					<Skeleton class="h-4 w-4/5 rounded-full" />
					<Skeleton class="h-4 w-1/3 rounded-full sm:hidden" />
				</div>
				<div class="grid grid-cols-2 gap-3">
					<div v-for="n in 2" :key="n" class="space-y-2">
						<Skeleton class="h-3 w-16 rounded-full" />
						<Skeleton class="h-11 w-full rounded-4 sm:h-10" />
					</div>
				</div>
				<Skeleton class="!mb-7 h-11 w-full rounded-4 sm:!mb-0 sm:h-10 sm:w-28" />
			</div>

			<LoadError
				v-else-if="!hours.data"
				class="max-w-md !py-0"
				title="Could not load the call hours"
				:loading="hours.loading"
				@retry="hours.reload()"
			/>

			<form v-else class="cs17-rise max-w-md space-y-6" @submit.prevent="save">
				<p class="text-pretty text-p-base text-ink-gray-7">
					Students can call during these hours every day{{ timeZone }}.
				</p>
				<div class="grid grid-cols-2 items-start gap-3">
					<TimePicker
						v-model="opensAt"
						v-bind="PICKER"
						label="Opens at"
						:disabled="saveCall.loading"
					/>
					<TimePicker
						v-model="closesAt"
						v-bind="PICKER"
						label="Closes at"
						:disabled="saveCall.loading"
						:error="isBackwards ? `Must be after ${opensAtText}.` : undefined"
					/>
				</div>
				<div class="flex flex-wrap items-center gap-x-4 gap-y-2">
					<Button
						type="submit"
						class="min-h-11 w-full sm:min-h-10 sm:w-auto sm:min-w-28"
						size="lg"
						variant="solid"
						label="Save hours"
						:loading="saveCall.loading"
						:disabled="!opensAt || !closesAt || !isChanged || isBackwards"
					/>
					<!-- Always there, so that the dialog keeps its height. -->
					<p
						class="flex min-h-5 w-full min-w-0 items-center justify-center gap-1.5 text-p-sm sm:w-auto sm:flex-1 sm:justify-start"
						:class="error ? 'text-ink-red-7' : 'text-ink-gray-6'"
						aria-live="polite"
					>
						<template v-if="error">{{ error }}</template>
						<template v-else-if="!isChanged">
							<span class="lucide-check size-4" aria-hidden="true" />Saved
						</template>
					</p>
				</div>
			</form>
		</div>
	</PanelLayout>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { Button, Skeleton, TimePicker, toast, useCall } from 'frappe-ui'
import LoadError from '@/components/common/LoadError.vue'
import PanelLayout from '@/components/settings/PanelLayout.vue'
import { useLoadFailed } from '@/composables/useLoadFailed'
import { frappeErrorMessage } from '@/lib/frappeError'
import { trySubmit } from '@/lib/trySubmit'

interface CallHours {
	opens_at: string
	closes_at: string
}

const PICKER = { size: 'lg', format: 'h:mm A', class: 'max-sm:[&_input]:min-h-11' } as const

// Hard spaces keep the bracket on one line.
const timeZone = window.system_timezone
	? ` (${timeZoneName(window.system_timezone).replaceAll(' ', '\u00A0')})`
	: ''

const saved = ref<CallHours>()
const opensAt = ref('')
const closesAt = ref('')
const error = ref('')

const isChanged = computed(
	() => opensAt.value !== saved.value?.opens_at || closesAt.value !== saved.value?.closes_at,
)

const isBackwards = computed(
	() => Boolean(opensAt.value && closesAt.value) && closesAt.value <= opensAt.value,
)
const opensAtText = computed(() => {
	const [hours, minutes] = opensAt.value.split(':').map(Number)
	const time = `${hours % 12 || 12}:${String(minutes).padStart(2, '0')}`
	return `${time} ${hours < 12 ? 'AM' : 'PM'}`
})
watch([opensAt, closesAt], () => (error.value = ''))

const hours = useCall<CallHours>({
	url: '/api/v2/method/cs17_portal.english_call.get_call_hours',
	onSuccess: show,
})
const failed = useLoadFailed(hours)

const saveCall = useCall<CallHours, CallHours>({
	url: '/api/v2/method/cs17_portal.english_call.set_call_hours',
	method: 'POST',
	immediate: false,
})

function show(data: CallHours) {
	saved.value = data
	opensAt.value = data.opens_at
	closesAt.value = data.closes_at
}

/** "India Standard Time" for "Asia/Kolkata". */
function timeZoneName(timeZone: string): string {
	const format = new Intl.DateTimeFormat('en', { timeZone, timeZoneName: 'long' })
	return format.formatToParts().find((part) => part.type === 'timeZoneName')?.value ?? timeZone
}

async function save() {
	error.value = ''
	const next = await trySubmit(saveCall, { opens_at: opensAt.value, closes_at: closesAt.value })
	if (!next) {
		error.value = frappeErrorMessage(saveCall.error, 'Could not save the call hours.')
		return
	}
	show(next)
	toast.success('Call hours saved')
}
</script>
