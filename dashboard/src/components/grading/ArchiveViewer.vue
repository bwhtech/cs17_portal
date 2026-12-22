<template>
	<div class="h-full bg-surface-base">
		<div v-if="failed || archive.error" class="flex h-full items-center justify-center p-6">
			<EmptyState
				v-if="isRefusal(archive.error)"
				class="!py-0"
				icon="lucide-file-archive"
				:title="frappeErrorMessage(archive.error, 'This archive could not be read.')"
			>
				<template v-if="!fileMissing" #action>
					<Button icon-left="lucide-download" label="Download" :href="fileUrl" />
				</template>
			</EmptyState>
			<LoadError
				v-else
				class="!py-0"
				title="Could not load this archive"
				:loading="archive.loading"
				@retry="archive.reload()"
			/>
		</div>

		<div v-else-if="!archive.data" class="cs17-delay-in h-full p-4">
			<Skeleton class="h-full w-full" />
		</div>

		<FileBrowser v-else :files="archive.data.entries" empty-title="This archive is empty">
			<template #header>
				<div
					class="flex items-center gap-2 border-b border-outline-gray-1 py-1.5 pl-4 pr-2"
				>
					<p class="min-w-0 flex-1 truncate font-mono text-sm text-ink-gray-7">
						{{ archive.data.filename }}
					</p>
					<Button
						variant="ghost"
						icon="lucide-download"
						aria-label="Download archive"
						tooltip="Download"
						:href="fileUrl"
					/>
				</div>
			</template>
		</FileBrowser>
	</div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Button, Skeleton, useCall } from 'frappe-ui'
import EmptyState from '@/components/common/EmptyState.vue'
import FileBrowser from '@/components/common/FileBrowser.vue'
import LoadError from '@/components/common/LoadError.vue'
import { useLoadFailed } from '@/composables/useLoadFailed'
import type { ArchiveEntry } from '@/lib/archive'
import { frappeErrorMessage, isRefusal } from '@/lib/frappeError'

const props = defineProps<{
	submission: string
	fileUrl: string
}>()

const archive = useCall<{ filename: string; entries: ArchiveEntry[] }, { submission: string }>({
	url: '/api/v2/method/cs17_portal.submission_archive.get_submission_archive',
	method: 'GET',
	params: () => ({ submission: props.submission }),
	refetch: true,
})

const failed = useLoadFailed(archive, { except: isRefusal })

const fileMissing = computed(() => archive.error?.type === 'DoesNotExistError')
</script>
