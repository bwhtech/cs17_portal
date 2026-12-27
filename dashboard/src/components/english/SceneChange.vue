<template>
	<div
		role="status"
		class="change flex w-full max-w-3xl flex-col items-center gap-4 px-5 py-4 text-center sm:gap-6"
	>
		<component
			:is="partner?.avatar ?? tutor.avatar"
			mood="listening"
			shadow
			class="h-[clamp(116px,min(24dvh,38vw),220px)] max-h-[28dvh] max-w-full"
		/>
		<div class="w-full">
			<p v-if="partner" class="mb-1 text-2xl-medium text-ink-gray-7 sm:text-3xl-medium">
				Now you are talking to
			</p>
			<p
				class="text-balance break-words text-7xl-semibold leading-tight text-[color:var(--tutor)] sm:text-10xl-semibold"
			>
				{{ partner?.role ?? `Back with ${tutorName}` }}
			</p>
		</div>
		<p
			v-if="partner"
			class="flex max-w-full items-center gap-2 text-lg text-ink-teal-7 sm:text-2xl"
		>
			<span class="lucide-user-round size-5 shrink-0" aria-hidden="true" />
			<span class="min-w-0 text-balance break-words">
				You are: <strong class="font-semibold">{{ partner.student_role }}</strong>
			</span>
		</p>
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
@media (prefers-reduced-motion: no-preference) {
	.change {
		animation: arrive 240ms cubic-bezier(0.23, 1, 0.32, 1);
	}
}
@keyframes arrive {
	from {
		opacity: 0;
		transform: translateY(8px);
	}
}
</style>
