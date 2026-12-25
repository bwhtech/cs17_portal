<!-- One of the equal boxes below the timetable. The slot holds its `<li>` rows. -->
<template>
	<section
		class="flex min-h-40 flex-col rounded-6 border border-outline-gray-2 p-4"
		:aria-labelledby="titleId"
	>
		<div class="flex min-h-7 items-center justify-between gap-3">
			<h2 :id="titleId" class="text-lg-semibold text-ink-gray-8">{{ title }}</h2>
			<Button
				v-if="editable"
				variant="ghost"
				icon="lucide-pencil"
				:tooltip="editLabel"
				:aria-label="editLabel"
				@click="emit('edit')"
			/>
		</div>
		<ul v-if="!empty" class="mt-1 divide-y divide-outline-gray-1">
			<slot />
		</ul>
		<div
			v-else
			class="flex flex-1 flex-col items-center justify-center gap-2 pb-4 text-center text-ink-gray-6"
		>
			<span :class="icon" class="size-5" aria-hidden="true" />
			<p class="whitespace-pre-line text-p-sm">{{ emptyText }}</p>
		</div>
	</section>
</template>

<script setup lang="ts">
import { useId } from 'vue'
import { Button } from 'frappe-ui'

defineProps<{
	title: string
	icon: string
	empty: boolean
	emptyText: string
	editable: boolean
	editLabel: string
}>()

const emit = defineEmits<{ edit: [] }>()

const titleId = useId()
</script>
