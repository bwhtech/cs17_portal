<template>
	<div role="status" class="change flex w-full max-w-3xl flex-col items-center px-5 text-center">
		<!-- The talk has the student's role here. With the same room, the portrait stays in place. -->
		<div class="role h-5 shrink-0 sm:h-6" aria-hidden="true" />
		<component
			:is="partner?.avatar ?? tutor.avatar"
			mood="listening"
			class="portrait max-w-full"
		/>
		<div class="names text w-full space-y-4">
			<div>
				<p class="mb-1 text-2xl-medium text-ink-gray-7 sm:text-3xl-medium">
					{{ partner ? 'Now you are talking to' : 'You are back with' }}
				</p>
				<p
					class="text-balance break-words text-7xl-semibold leading-tight text-[color:var(--tutor)] sm:text-10xl-semibold"
				>
					{{ partner?.role ?? tutorName }}
				</p>
			</div>
			<p
				v-if="partner"
				class="flex max-w-full items-center justify-center gap-2 text-lg text-ink-gray-7 sm:text-2xl"
			>
				<span class="lucide-user-round size-5 shrink-0" aria-hidden="true" />
				<span class="min-w-0 text-balance break-words">
					You are:
					<strong class="font-semibold text-ink-gray-9">{{
						partner.student_role
					}}</strong>
				</span>
			</p>
		</div>
	</div>
</template>

<script setup lang="ts">
import type { CharacterName, Friend } from './characters'
import { CHARACTERS } from './characters'
import type { Scene } from './english'

/** Without a partner, the talk goes back to the tutor. */
const props = defineProps<{ partner?: Scene & Friend; tutorName: CharacterName }>()

const tutor = CHARACTERS[props.tutorName]
</script>

<style scoped>
/* Hold the portrait still while the new roles are read. */
.change :deep(svg[data-mood] *) {
	animation: none;
}
.portrait {
	height: var(--portrait);
}
/* As tall as the turn and the words that stand here in the talk. */
.names {
	min-height: calc(2.5rem + var(--gap) + var(--words));
}
</style>
