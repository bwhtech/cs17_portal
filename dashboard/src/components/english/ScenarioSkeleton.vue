<template>
	<div class="space-y-6" aria-hidden="true">
		<div class="space-y-4 rounded-7 border border-outline-gray-1 p-5 sm:p-7">
			<Skeleton class="h-4 w-28 rounded-full" />
			<Skeleton class="h-7 w-52 rounded-full" />
			<div class="space-y-3 pt-1">
				<Skeleton
					v-for="(width, index) in LINES"
					:key="index"
					class="h-4 rounded-full"
					:style="{ width }"
				/>
			</div>
			<Skeleton class="!mt-6 h-16 w-full rounded-6" />
		</div>
		<div class="space-y-5 rounded-7 border border-outline-gray-1 p-5 sm:p-7">
			<Skeleton class="h-5 w-40 rounded-full" />
			<HomeworkSkeleton />
		</div>
	</div>
</template>

<script setup lang="ts">
import { Skeleton } from 'frappe-ui'
import HomeworkSkeleton from './HomeworkSkeleton.vue'

const LINES = ['94%', '58%', '88%', '96%', '64%', '80%']
</script>
