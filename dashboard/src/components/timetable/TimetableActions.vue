<!-- The header buttons for faculty. On a phone there is room for one, so they share a menu. -->
<template>
	<Dropdown v-if="!isDesktop && hasClasses" :options="options" align="end">
		<Button variant="ghost" icon="lucide-ellipsis" aria-label="More actions" />
	</Dropdown>
	<template v-else>
		<CopyQuarterButton
			v-if="isDesktop && timetable.copy_from?.length"
			:cohort="cohort"
			:quarter="quarter"
			:sources="timetable.copy_from"
			@copied="emit('changed')"
		/>
		<Button
			v-if="hasClasses"
			icon-left="lucide-eraser"
			label="Clear"
			:tooltip="`Delete all classes of ${quarter}`"
			@click="confirmClear"
		/>
		<Button icon-left="lucide-clock" label="Edit times" @click="emit('editTimes')" />
	</template>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Button, Dropdown, dialog, useCall } from 'frappe-ui'
import CopyQuarterButton from '@/components/timetable/CopyQuarterButton.vue'
import type { Timetable } from '@/components/timetable/timetable'
import { useBreakpoint } from '@/composables/useBreakpoint'
import { frappeErrorMessage } from '@/lib/frappeError'
import { toast } from '@/lib/toast'
import { trySubmit } from '@/lib/trySubmit'

const props = defineProps<{ cohort: string; quarter: string; timetable: Timetable }>()

const emit = defineEmits<{ editTimes: []; changed: [] }>()

const { isDesktop } = useBreakpoint()
const hasClasses = computed(() => props.timetable.classes.length > 0)

const options = [
	{ label: 'Edit times', icon: 'lucide-clock', onClick: () => emit('editTimes') },
	{ label: 'Clear', icon: 'lucide-eraser', theme: 'red' as const, onClick: confirmClear },
]

const clearCall = useCall<null, { cohort: string; quarter: string }>({
	url: '/api/v2/method/cs17_portal.timetable.clear_classes',
	method: 'POST',
	immediate: false,
})

function confirmClear() {
	const { cohort, quarter, timetable } = props
	const count = timetable.classes.length
	dialog.danger({
		title: `Clear the ${quarter} timetable?`,
		message: `This deletes ${count === 1 ? 'its 1 class' : `all ${count} classes`}. The class times, topics, exams and holidays stay. This cannot be undone.`,
		confirmLabel: 'Clear',
		// An error keeps the dialog open and shows in it.
		onConfirm: async () => {
			await trySubmit(clearCall, { cohort, quarter })
			if (clearCall.error) {
				throw new Error(
					frappeErrorMessage(clearCall.error, 'Could not clear the timetable.'),
				)
			}
			toast.success(`${quarter} timetable cleared`)
			emit('changed')
		},
	})
}
</script>
