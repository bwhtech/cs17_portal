<template>
	<div class="space-y-7" aria-hidden="true">
		<Skeleton class="h-16 w-full rounded-6" />
		<div v-for="(widths, index) in SECTIONS" :key="index" class="space-y-3">
			<Skeleton class="h-5 w-32 rounded-full" />
			<Skeleton
				v-for="width in widths"
				:key="width"
				class="h-4 rounded-full"
				:style="{ width }"
			/>
		</div>
	</div>
</template>

<script setup lang="ts">
import { Skeleton } from 'frappe-ui'

const SECTIONS = [
	['92%', '60%'],
	['70%', '84%', '52%'],
	['44%', '30%'],
]
</script>
