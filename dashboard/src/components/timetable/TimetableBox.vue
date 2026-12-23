<template>
	<component
		:is="editable ? 'button' : 'div'"
		v-if="row"
		:type="editable ? 'button' : undefined"
		class="flex h-full w-full flex-col items-center justify-center gap-1.5 px-2 py-2 text-center"
		:class="[
			isFilled && color?.fill,
			editable && 'transition-colors focus-visible:-outline-offset-2',
			editable && (isFilled ? color?.hover : 'hover:bg-surface-gray-2'),
		]"
		@click="editable && emit('select')"
	>
		<!-- No teacher means practice or free study: muted, so taught classes stand out. -->
		<span
			class="max-w-full break-words"
			:class="color ? ['text-base-medium', color.text] : 'text-base text-ink-gray-6'"
		>
			{{ row.subject }}
		</span>
		<span v-if="row.sub_heading" class="max-w-full break-words text-sm text-ink-gray-7">
			{{ row.sub_heading }}
		</span>
		<span v-if="row.teacher" class="max-w-full truncate text-sm text-ink-gray-6">
			{{ row.teacher.full_name }}
		</span>
		<span v-if="isOwn" class="sr-only">Your class</span>
	</component>

	<button
		v-else-if="editable"
		type="button"
		class="flex h-full w-full items-center justify-center text-ink-gray-5 transition-opacity hover:bg-surface-gray-2 hover:opacity-100 focus-visible:opacity-100 md:opacity-0 [@media(hover:none)]:opacity-100"
		:aria-label="`Add a class on ${cell.day}, ${formatTimeRange(cell)}`"
		@click="emit('select')"
	>
		<span class="lucide-plus size-4" aria-hidden="true" />
	</button>

	<span v-else class="flex h-full items-center justify-center text-sm text-ink-gray-6">Free</span>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import {
	formatTimeRange,
	subjectColor,
	type Timetable,
	type TimetableCell,
} from '@/components/timetable/timetable'
import { useSession } from '@/composables/useSession'

const props = defineProps<{ timetable: Timetable; cell: TimetableCell; editable: boolean }>()

const emit = defineEmits<{ select: [] }>()

const { user, isFaculty } = useSession()
const row = computed(() => props.cell.class)
const isOwn = computed(() => Boolean(user.value) && row.value?.teacher?.user === user.value)
const color = computed(() =>
	row.value?.teacher ? subjectColor(props.timetable, row.value.subject) : null,
)
/** Faculty see their own classes filled; for a student every taught class is theirs. */
const isFilled = computed(() => isOwn.value || !isFaculty.value)
</script>
