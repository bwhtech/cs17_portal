<template>
	<div class="flex h-full flex-col bg-surface-base md:flex-row">
		<div
			class="flex max-h-56 shrink-0 flex-col border-b border-outline-gray-1 md:max-h-none md:w-80 md:border-b-0 lg:w-96 md:border-r"
		>
			<slot name="header" />

			<EmptyState v-if="!nodes.length" icon="lucide-folder-open" :title="emptyTitle" />
			<div v-else class="min-h-0 flex-1 overflow-auto p-2" @focusin="onFocus">
				<Tree
					v-model:expanded="expanded"
					:nodes="nodes"
					node-key="path"
					guides="lines"
					aria-label="Files"
				>
					<template #item="{ node, expanded: isOpen }">
						<div
							:data-file="filePath(node)"
							:class="[
								'-mx-1.5 flex min-w-0 flex-1 cursor-pointer items-center gap-1.5 rounded-5 px-1.5 py-1',
								node.path === selectedPath
									? 'bg-surface-gray-3'
									: 'hover:bg-surface-gray-2',
							]"
							@click="select(node)"
						>
							<span
								:class="[iconOf(node, isOpen), 'size-4 shrink-0 text-ink-gray-5']"
								aria-hidden="true"
							/>
							<span
								class="truncate text-base text-ink-gray-8"
								:title="node.label"
								v-text="node.label"
							/>
						</div>
					</template>
				</Tree>
			</div>
		</div>

		<div class="flex min-h-0 min-w-0 flex-1 flex-col">
			<template v-if="selected">
				<div
					class="flex items-center gap-3 border-b border-outline-gray-1 px-4 py-2.5 text-sm"
				>
					<p class="min-w-0 flex-1 truncate font-mono text-ink-gray-8">
						{{ selected.path }}
					</p>
					<span class="shrink-0 text-ink-gray-5">{{ formatBytes(selected.size) }}</span>
					<TabButtons
						v-if="showsAsPage"
						v-model="pageView"
						:options="PAGE_VIEWS"
						aria-label="Show this page as"
					/>
					<Button
						v-if="showsAsPage && pageView === 'page' && canFullScreen"
						variant="ghost"
						icon="lucide-maximize"
						aria-label="Full screen"
						tooltip="Full screen"
						@click="preview?.showFullScreen()"
					/>
				</div>

				<WebPreview
					v-if="showsAsPage && pageView === 'page'"
					ref="preview"
					class="min-h-0 flex-1"
					:files="files"
					:allow-autoplay="allowAutoplay"
					:page="selected.path"
					@update:page="selectedPath = $event"
				/>
				<div v-else class="min-h-0 flex-1 overflow-auto">
					<div
						v-if="selected.preview === 'image'"
						class="flex h-full items-center justify-center p-4"
					>
						<img
							:src="selected.content ?? undefined"
							:alt="selected.path"
							class="max-h-full max-w-full rounded-3 object-contain"
						/>
					</div>
					<p
						v-else-if="selected.preview === 'text' && selected.content"
						class="whitespace-pre-wrap break-words p-4 font-mono text-sm text-ink-gray-8"
					>
						{{ selected.content }}
					</p>
					<EmptyState
						v-else
						icon="lucide-file"
						:title="
							selected.preview === 'text'
								? 'This file is empty'
								: 'No preview for this file'
						"
					/>
				</div>
			</template>
		</div>
	</div>
</template>

<script setup lang="ts">
import { computed, ref, useTemplateRef, watch } from 'vue'
import { Button, TabButtons, Tree, type TreeNode } from 'frappe-ui'
import EmptyState from '@/components/common/EmptyState.vue'
import WebPreview from '@/components/web/WebPreview.vue'
import {
	buildArchiveTree,
	firstFile,
	folderPaths,
	formatBytes,
	isFolder,
	type ArchiveEntry,
	type ArchiveNode,
} from '@/lib/archive'
import { homePage, isWebPage } from '@/lib/webPage'

const PAGE_VIEWS = [
	{ label: 'Page', value: 'page' },
	{ label: 'Code', value: 'code' },
]

const props = defineProps<{ files: ArchiveEntry[]; emptyTitle: string; allowAutoplay?: boolean }>()

const nodes = computed(() => buildArchiveTree(props.files))

const expanded = ref<string[]>([])
const selectedPath = ref<string | null>(null)
const pageView = ref('page')
const preview = useTemplateRef('preview')
const canFullScreen = document.fullscreenEnabled

watch(
	nodes,
	(tree) => {
		expanded.value = folderPaths(tree)
		selectedPath.value =
			homePage(props.files.map((file) => file.path)) ?? firstFile(tree)?.path ?? null
	},
	{ immediate: true },
)

const selected = computed(
	() => props.files.find((file) => file.path === selectedPath.value) ?? null,
)

const showsAsPage = computed(
	() => selected.value?.preview === 'text' && isWebPage(selected.value.path),
)

function filePath(node: TreeNode): string | undefined {
	return isFolder(node as ArchiveNode) ? undefined : (node as ArchiveNode).path
}

function select(node: TreeNode) {
	selectedPath.value = filePath(node) ?? selectedPath.value
}

// The tree has no select event: a row is chosen when focus lands on it, so the
// arrow keys preview files as they move.
function onFocus(event: FocusEvent) {
	const path = (event.target as HTMLElement)
		.querySelector(':scope > [data-slot="row"] [data-file]')
		?.getAttribute('data-file')
	if (path) selectedPath.value = path
}

function iconOf(node: TreeNode, isOpen: boolean): string {
	const { entry } = node as ArchiveNode
	if (isFolder(node as ArchiveNode)) return isOpen ? 'lucide-folder-open' : 'lucide-folder'
	if (entry?.preview === 'image') return 'lucide-image'
	return entry?.preview === 'text' ? 'lucide-file-text' : 'lucide-file'
}
</script>
