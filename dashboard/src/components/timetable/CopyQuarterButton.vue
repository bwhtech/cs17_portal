<!-- Fills a quarter without classes with the class times and classes of a quarter you choose. -->
<template>
	<Dropdown :options="options" align="center">
		<Button
			icon-left="lucide-copy"
			icon-right="lucide-chevron-down"
			label="Copy from"
			:loading="copyCall.loading"
		/>
	</Dropdown>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Button, Dropdown, dialog, useCall } from 'frappe-ui'
import { frappeErrorMessage } from '@/lib/frappeError'
import { toast } from '@/lib/toast'
import { trySubmit } from '@/lib/trySubmit'

const props = defineProps<{ cohort: string; quarter: string; sources: string[] }>()

const emit = defineEmits<{ copied: [] }>()

const options = computed(() =>
	props.sources.map((source) => ({ label: source, onClick: () => confirmCopy(source) })),
)

const copyCall = useCall<null, { cohort: string; quarter: string; source: string }>({
	url: '/api/v2/method/cs17_portal.timetable.copy_quarter',
	method: 'POST',
	immediate: false,
})

function confirmCopy(source: string) {
	const { cohort, quarter } = props
	dialog.confirm({
		title: `Copy ${source} to ${quarter}?`,
		message: `${quarter} gets the class times and classes of ${source}. Topics, exams and holidays are not copied.`,
		confirmLabel: 'Copy',
		// An error keeps the dialog open and shows in it.
		onConfirm: async () => {
			await trySubmit(copyCall, { cohort, quarter, source })
			if (copyCall.error) {
				throw new Error(frappeErrorMessage(copyCall.error, `Could not copy ${source}.`))
			}
			toast.success(`${source} copied to ${quarter}`)
			emit('copied')
		},
	})
}
</script>
