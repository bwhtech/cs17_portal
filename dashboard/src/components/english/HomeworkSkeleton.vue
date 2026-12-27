<template>
	<div class="space-y-4" aria-hidden="true">
		<Skeleton class="h-1 w-full rounded-full" />
		<Skeleton class="h-7 w-3/4 rounded-full" />
		<Skeleton class="h-14 w-1/2 rounded-4" />
		<Skeleton class="h-16 w-full rounded-6" />
		<Skeleton class="h-11 w-full rounded-5 sm:w-32" />
	</div>
</template>

<script setup lang="ts">
import { Skeleton } from 'frappe-ui'
</script>
