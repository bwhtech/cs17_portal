<template>
	<PanelLayout title="English calls">
		<div class="pt-6">
			<Skeleton v-if="!hours.data && !failed" class="cs17-delay-in h-14 w-full rounded-2" />

			<LoadError
				v-else-if="!hours.data"
				class="!py-0"
				title="Could not load the call hours"
				:loading="hours.loading"
				@retry="hours.reload()"
			/>

			<form v-else class="space-y-6" @submit.prevent="save">
				<p class="text-p-sm text-ink-gray-5">
					Students can start their daily call between these times. This changes it for
					every student, at once.
				</p>
				<div class="grid grid-cols-2 gap-3">
					<TimePicker v-model="opensAt" label="Opens at" format="h:mm A" />
					<TimePicker v-model="closesAt" label="Closes at" format="h:mm A" />
				</div>
				<ErrorMessage :message="error" />
				<Button
					type="submit"
					variant="solid"
					label="Save"
					:loading="saveCall.loading"
					:disabled="!opensAt || !closesAt || !isChanged"
				/>
			</form>
		</div>
	</PanelLayout>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { Button, ErrorMessage, Skeleton, TimePicker, toast, useCall } from 'frappe-ui'
import LoadError from '@/components/common/LoadError.vue'
import PanelLayout from '@/components/settings/PanelLayout.vue'
import { useLoadFailed } from '@/composables/useLoadFailed'
import { frappeErrorMessage } from '@/lib/frappeError'
import { trySubmit } from '@/lib/trySubmit'

interface CallHours {
	opens_at: string
	closes_at: string
}

const saved = ref<CallHours>()
const opensAt = ref('')
const closesAt = ref('')
const error = ref('')

const isChanged = computed(
	() => opensAt.value !== saved.value?.opens_at || closesAt.value !== saved.value?.closes_at,
)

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
