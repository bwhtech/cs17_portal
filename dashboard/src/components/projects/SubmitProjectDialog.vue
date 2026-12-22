<template>
	<Dialog :open="open" :title="heading" @update:open="emit('update:open', $event)">
		<template #default>
			<div v-if="succeeded" class="break-words text-p-base text-ink-gray-7">
				Your project was submitted to {{ target?.title }}.
			</div>

			<div v-else-if="target" class="space-y-3">
				<p class="break-words text-p-base text-ink-gray-7">
					It will be submitted to {{ target.title }}. Your current project is snapshotted;
					you can revise it until the deadline.
				</p>
				<ErrorMessage :message="error" />
			</div>

			<div v-else class="space-y-3">
				<p class="text-p-base text-ink-gray-7">
					Pick a {{ projectType }} assignment to submit this project to.
				</p>

				<div v-if="assignments.loading" class="space-y-2">
					<Skeleton v-for="n in 2" :key="n" class="h-7 rounded-4" />
				</div>
				<p v-else-if="!options.length" class="text-p-sm text-ink-gray-5">
					No open {{ projectType }} assignments in your cohort.
				</p>
				<div v-else class="space-y-2">
					<Button
						v-for="assignment in options"
						:key="assignment.name"
						class="!h-auto w-full !justify-start py-1.5 text-left"
						@click="chosen = assignment"
					>
						<span class="block whitespace-normal break-words leading-5">
							{{ assignment.title }}
						</span>
						<span
							v-if="assignment.due_date"
							class="block whitespace-normal text-sm leading-5 text-ink-gray-5"
						>
							Due {{ formatDateTime(assignment.due_date) }}
						</span>
					</Button>
				</div>
			</div>
		</template>

		<template #actions>
			<div class="flex justify-end gap-2">
				<template v-if="succeeded">
					<Button label="Close" @click="emit('update:open', false)" />
					<Button
						variant="solid"
						theme="gray"
						label="Go to Dashboard"
						route="/"
						@click="emit('update:open', false)"
					/>
				</template>
				<template v-else-if="target">
					<Button label="Cancel" :disabled="submitting" @click="cancelConfirm" />
					<Button
						variant="solid"
						theme="gray"
						label="Submit"
						:loading="submitting"
						@click="confirmSubmit"
					/>
				</template>
				<Button v-else label="Cancel" @click="emit('update:open', false)" />
			</div>
		</template>
	</Dialog>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { Button, Dialog, ErrorMessage, Skeleton, useCall } from 'frappe-ui'
import { useSession } from '@/composables/useSession'
import { formatDateTime } from '@/lib/dates'
import { frappeErrorMessage } from '@/lib/frappeError'
import { trySubmit } from '@/lib/trySubmit'
import type { CS17Assignment, ProjectType, StudentAssignmentsResponse } from '@/types'

type SubmittedType = Exclude<ProjectType, 'Web'>

const props = defineProps<{
	open: boolean
	/** The `CS17 Project` being submitted. */
	project: string
	projectType: SubmittedType
	/** From `?assignment=` — skips the picker when it names a listed assignment. */
	presetAssignment?: string | null
}>()

const emit = defineEmits<{ 'update:open': [value: boolean] }>()

const SUBMIT_METHODS: Record<SubmittedType, string> = {
	Scratch: 'submit_scratch_project',
	Python: 'submit_python_project',
}

const { cohort } = useSession()

// Only the student's own cohort has assignments they can submit to, so the
// list waits for the dialog rather than loading with every editor page.
const assignments = useCall<StudentAssignmentsResponse>({
	url: '/api/v2/method/cs17_portal.api.get_student_assignments',
	immediate: false,
})

const submitProject = useCall<{ name: string }, { assignment: string; project: string }>({
	url: `/api/v2/method/cs17_portal.api.${SUBMIT_METHODS[props.projectType]}`,
	method: 'POST',
	immediate: false,
})

const chosen = ref<CS17Assignment | null>(null)
const succeeded = ref(false)
const error = ref('')
const submitting = computed(() => submitProject.loading)

const options = computed(() =>
	(assignments.data?.assignments ?? [])
		.filter((assignment) => assignment.submission_type === props.projectType)
		.reverse(),
)

const preset = computed(
	() => options.value.find((assignment) => assignment.name === props.presetAssignment) ?? null,
)
const target = computed(() => chosen.value ?? preset.value)

const heading = computed(() => {
	if (succeeded.value) return 'Submission successful'
	if (target.value) return 'Submit this project?'
	return 'Submit to an assignment'
})

watch(
	() => props.open,
	(open) => {
		if (!open) return
		chosen.value = null
		succeeded.value = false
		error.value = ''
		if (cohort.value) assignments.reload()
	},
)

/** Cancel steps back to the picker when the student got there by choosing. */
function cancelConfirm() {
	if (chosen.value) {
		chosen.value = null
		error.value = ''
		return
	}
	emit('update:open', false)
}

async function confirmSubmit() {
	if (!target.value) return
	error.value = ''
	const submitted = await trySubmit(submitProject, {
		assignment: target.value.name,
		project: props.project,
	})
	if (submitProject.error || !submitted) {
		error.value = frappeErrorMessage(submitProject.error, 'Could not submit the project.')
		return
	}
	succeeded.value = true
}
</script>
