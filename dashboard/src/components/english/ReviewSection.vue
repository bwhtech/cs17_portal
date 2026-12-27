<template>
	<section>
		<div class="mb-3 flex flex-wrap items-center justify-between gap-x-3 gap-y-2">
			<h3 class="flex items-center gap-2 text-lg-semibold text-ink-gray-9">
				<span
					:class="[icon, 'size-4.5 shrink-0 text-[color:var(--tutor)]']"
					aria-hidden="true"
				/>
				{{ title }}
			</h3>
			<slot name="action" />
		</div>
		<slot />
	</section>
</template>

<script setup lang="ts">
defineProps<{ title: string; icon: string }>()
defineSlots<{ default: () => unknown; action?: () => unknown }>()
</script>
