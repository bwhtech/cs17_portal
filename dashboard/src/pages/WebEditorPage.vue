<template>
	<div
		class="flex h-full flex-col overflow-hidden bg-surface-base md:absolute md:inset-0"
		:class="{ 'max-md:min-h-[36rem]': !isZen }"
	>
		<div
			class="flex min-h-12 shrink-0 items-center gap-2 border-b border-outline-gray-1 px-3 sm:px-5"
		>
			<Button
				variant="ghost"
				icon="lucide-arrow-left"
				aria-label="Back to projects"
				tooltip="Projects"
				:route="projectsPath"
			/>
			<h1 class="min-w-0 truncate text-base text-ink-gray-8" :title="title">{{ title }}</h1>
			<span
				v-if="statusLabel"
				class="shrink-0 text-sm"
				:class="status === 'error' ? 'text-ink-red-6' : 'hidden text-ink-gray-5 sm:inline'"
			>
				{{ statusLabel }}
			</span>

			<div class="ml-auto flex shrink-0 items-center gap-2">
				<Button
					:icon="isZen ? 'lucide-minimize-2' : 'lucide-maximize-2'"
					:aria-label="isZen ? 'Exit zen mode' : 'Enter zen mode'"
					:tooltip="isZen ? 'Exit zen mode' : 'Zen mode'"
					@click="toggle"
				/>
				<Button
					v-if="project.data"
					variant="solid"
					theme="gray"
					:icon-left="isDesktop ? 'lucide-save' : undefined"
					:icon="isDesktop ? undefined : 'lucide-save'"
					label="Save"
					:loading="status === 'saving'"
					@click="save"
				/>
			</div>
		</div>

		<div class="min-h-0 flex-1">
			<EmptyState
				v-if="failed"
				icon="lucide-triangle-alert"
				title="Could not open this project"
				description="It may have been removed, or it belongs to someone else."
			>
				<template #action>
					<Button label="Back to projects" :route="projectsPath" />
				</template>
			</EmptyState>

			<div v-else-if="!project.data" class="flex h-full items-center justify-center">
				<LoadingIndicator class="size-6 text-ink-gray-5" />
			</div>

			<div v-else class="flex h-full flex-col max-lg:overflow-y-auto lg:flex-row">
				<div
					class="flex min-w-0 flex-col border-outline-gray-1 max-lg:h-96 max-lg:shrink-0 max-lg:border-b lg:flex-1 lg:border-r"
				>
					<div
						class="flex shrink-0 items-center gap-1 border-b border-outline-gray-1 px-3 py-1.5"
					>
						<div
							class="flex min-w-0 flex-1 gap-1 overflow-x-auto"
							role="group"
							aria-label="Files"
						>
							<Button
								v-for="path in paths"
								:key="path"
								class="shrink-0"
								:variant="path === selectedPath ? 'subtle' : 'ghost'"
								:aria-pressed="path === selectedPath"
								:label="path"
								@click="selectedPath = path"
							/>
						</div>
						<Dropdown :options="addOptions" align="end">
							<Button
								variant="ghost"
								icon="lucide-plus"
								aria-label="Add files"
								:loading="uploading"
							/>
						</Dropdown>
						<Dropdown v-if="selectedPath" :options="fileOptions" align="end">
							<Button
								variant="ghost"
								icon="lucide-ellipsis"
								:aria-label="`Actions for ${selectedPath}`"
							/>
						</Dropdown>
					</div>

					<EmptyState
						v-if="!selectedPath"
						icon="lucide-file-plus"
						title="No files yet"
						description="Add an HTML file to start your page."
					/>
					<div
						v-else-if="isImage(selectedPath)"
						class="flex min-h-0 flex-1 items-center justify-center p-4"
					>
						<img
							:src="files[selectedPath]"
							:alt="selectedPath"
							class="max-h-full max-w-full rounded-3 object-contain"
						/>
					</div>
					<WebCodeEditor
						v-else
						:key="selectedPath"
						v-model="files[selectedPath]"
						class="min-h-0 flex-1"
						:path="selectedPath"
					/>
				</div>

				<div class="flex min-w-0 flex-col max-lg:h-[36rem] max-lg:shrink-0 lg:flex-1">
					<div
						class="flex min-h-10 shrink-0 items-center gap-2 border-b border-outline-gray-1 py-1.5 pl-4 pr-3 text-sm text-ink-gray-5"
					>
						<span class="min-w-0 flex-1 truncate">
							{{ previewPage ? `Preview of ${previewPage}` : 'Preview' }}
						</span>
						<Button
							v-if="previewPage && canFullScreen"
							variant="ghost"
							icon-left="lucide-maximize"
							label="Full screen"
							@click="preview?.showFullScreen()"
						/>
					</div>
					<WebPreview
						v-if="previewPage"
						ref="preview"
						v-model:page="previewPage"
						class="min-h-0 flex-1"
						:files="previewFiles"
					/>
					<EmptyState
						v-else
						icon="lucide-globe"
						title="Nothing to show yet"
						description="Your page shows here once there is an HTML file."
					/>
				</div>
			</div>
		</div>

		<input
			ref="fileInput"
			type="file"
			multiple
			hidden
			:accept="WEB_FILE_ACCEPT"
			aria-label="Upload files"
			@change="upload"
		/>
		<input
			ref="folderInput"
			type="file"
			webkitdirectory
			hidden
			aria-label="Upload a folder"
			@change="upload"
		/>
	</div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, shallowRef, useTemplateRef, watch } from 'vue'
import { onBeforeRouteLeave } from 'vue-router'
import { Button, Dropdown, LoadingIndicator, dialog, toast, useCall, usePageMeta } from 'frappe-ui'
import EmptyState from '@/components/common/EmptyState.vue'
import WebCodeEditor from '@/components/web/WebCodeEditor.vue'
import WebPreview from '@/components/web/WebPreview.vue'
import { useBreakpoint } from '@/composables/useBreakpoint'
import { useProjectsPath } from '@/composables/useProjectsPath'
import { onBeforeLogout } from '@/composables/useSession'
import { useZenMode, useZenOnMount } from '@/composables/useZenMode'
import type { ArchiveEntry } from '@/lib/archive'
import { frappeErrorMessage } from '@/lib/frappeError'
import { trySubmit } from '@/lib/trySubmit'
import {
	WEB_FILE_ACCEPT,
	isImage,
	readWebFile,
	uploadError,
	uploadPath,
	webFileNameError,
} from '@/lib/webFiles'
import { homePage, isWebPage, type WebFile } from '@/lib/webPage'
import type { CS17Project } from '@/types'

const AUTOSAVE_IDLE_MS = 2000
const PREVIEW_IDLE_MS = 400

type Files = Record<string, string>

const props = defineProps<{ id: string }>()

const projectsPath = useProjectsPath()
const { isDesktop } = useBreakpoint()
const { isZen, toggle } = useZenMode()
useZenOnMount()

const project = useCall<
	Pick<CS17Project, 'name' | 'project_title' | 'last_saved_at'> & { files: ArchiveEntry[] },
	{ project: string }
>({
	url: '/api/v2/method/cs17_portal.web_project.get_web_project',
	params: () => ({ project: props.id }),
	refetch: true,
})
const failed = computed(() => Boolean(project.error) && !project.data)
const title = computed(() => project.data?.project_title ?? 'Project')
usePageMeta(() => ({ title: `${title.value} | CS17 Portal` }))

const saveCall = useCall<
	{ last_saved_at: string },
	{ project: string; files: Record<string, string | null> }
>({
	url: '/api/v2/method/cs17_portal.web_project.save_web_project',
	method: 'POST',
	immediate: false,
})

const files = ref<Files>({})
const savedFiles = shallowRef<Files>({})
const selectedPath = ref<string | null>(null)
const previewPage = ref<string | null>(null)
const preview = useTemplateRef('preview')
const canFullScreen = document.fullscreenEnabled
const previewFiles = shallowRef<WebFile[]>([])
const status = ref<'idle' | 'saving' | 'saved' | 'error'>('idle')

const paths = computed(() =>
	Object.keys(files.value).sort((a, b) => sortRank(a) - sortRank(b) || a.localeCompare(b)),
)

const statusLabel = computed(
	() => ({ idle: '', saving: 'Saving…', saved: 'Saved', error: 'Save failed' })[status.value],
)

let opened = false
let previewedFiles: Files = {}
let autosaveTimer: ReturnType<typeof setTimeout> | undefined
let previewTimer: ReturnType<typeof setTimeout> | undefined
let saving: Promise<boolean> = Promise.resolve(true)
let saveBeforeLeaveFailed = false

watch(
	() => project.data,
	(doc) => {
		if (!doc || opened) return
		opened = true
		savedFiles.value = Object.fromEntries(
			doc.files.map((file) => [file.path, file.content ?? '']),
		)
		files.value = { ...savedFiles.value }
		selectedPath.value = homePage(paths.value) ?? paths.value[0] ?? null
		updatePreview()
	},
	{ immediate: true },
)

watch(selectedPath, (path) => {
	if (path && isWebPage(path)) previewPage.value = path
})

watch(
	files,
	() => {
		clearTimeout(previewTimer)
		previewTimer = setTimeout(updatePreview, PREVIEW_IDLE_MS)
		clearTimeout(autosaveTimer)
		if (!hasUnsavedEdits()) return
		saveBeforeLeaveFailed = false
		status.value = 'idle'
		autosaveTimer = setTimeout(save, AUTOSAVE_IDLE_MS)
	},
	{ deep: true },
)

function sortRank(path: string): number {
	if (/^index\.html?$/i.test(path)) return 0
	if (isWebPage(path)) return 1
	return isImage(path) ? 3 : 2
}

function updatePreview() {
	if (!Object.keys(changesSince(previewedFiles, files.value)).length) return
	previewedFiles = { ...files.value }
	previewFiles.value = paths.value.map((path) => ({
		path,
		preview: isImage(path) ? 'image' : 'text',
		content: files.value[path],
	}))
	if (!previewPage.value || !(previewPage.value in files.value))
		previewPage.value = homePage(paths.value)
}

function changesSince(saved: Files, current: Files): Record<string, string | null> {
	const changed = Object.entries(current).filter(([path, content]) => saved[path] !== content)
	const removed = Object.keys(saved).filter((path) => !(path in current))
	return Object.fromEntries([...changed, ...removed.map((path) => [path, null])])
}

function hasUnsavedEdits() {
	return opened && Object.keys(changesSince(savedFiles.value, files.value)).length > 0
}

function save(): Promise<boolean> {
	clearTimeout(autosaveTimer)
	saving = saving.then(saveLatest)
	return saving
}

async function saveLatest(): Promise<boolean> {
	const current = { ...files.value }
	const changes = changesSince(savedFiles.value, current)
	if (!Object.keys(changes).length) return true
	status.value = 'saving'
	const saved = await trySubmit(saveCall, { project: props.id, files: changes })
	if (saveCall.error || !saved) {
		status.value = 'error'
		toast.error(frappeErrorMessage(saveCall.error, 'Could not save the project.'))
		return false
	}
	savedFiles.value = current
	status.value = hasUnsavedEdits() ? 'idle' : 'saved'
	return true
}

const fileInput = useTemplateRef('fileInput')
const folderInput = useTemplateRef('folderInput')
const uploading = ref(false)

const addOptions = [
	{ label: 'New file', icon: 'lucide-file-plus', onClick: promptForNewFile },
	{ label: 'Upload files', icon: 'lucide-upload', onClick: () => fileInput.value?.click() },
	{
		label: 'Upload a folder',
		icon: 'lucide-folder-up',
		onClick: () => folderInput.value?.click(),
	},
]

const fileOptions = computed(() => [
	...(isImage(selectedPath.value ?? '')
		? []
		: [{ label: 'Rename', icon: 'lucide-pencil', onClick: promptForRename }]),
	{
		label: 'Delete',
		icon: 'lucide-trash-2',
		theme: 'red' as const,
		onClick: confirmDelete,
	},
])

async function upload(event: Event) {
	const input = event.target as HTMLInputElement
	const chosen = Array.from(input.files ?? []).filter(
		(file) => !/(^|\/)\./.test(uploadPath(file)),
	)
	const accepted = chosen.filter((file) => !uploadError(file))
	const refused = chosen.flatMap((file) => uploadError(file) ?? [])
	uploading.value = true
	try {
		const contents = await Promise.all(accepted.map(readWebFile))
		const uploaded = Object.fromEntries(
			accepted.map((file, index) => [uploadPath(file), contents[index]]),
		)
		files.value = { ...files.value, ...uploaded }
		selectedPath.value =
			homePage(Object.keys(uploaded)) ?? Object.keys(uploaded)[0] ?? selectedPath.value
	} catch {
		toast.error('Could not read those files.')
	}
	uploading.value = false
	input.value = ''
	if (refused.length === 1) toast.error(refused[0])
	else if (refused.length) toast.error(`${refused.length} files were left out. ${refused[0]}`)
}

function promptForNewFile() {
	dialog.prompt({
		title: 'New file',
		fields: [
			{
				name: 'path',
				label: 'File name',
				placeholder: 'about.html',
				required: true,
				validate: (value: string) =>
					webFileNameError(String(value ?? '').trim(), paths.value),
			},
		],
		confirmLabel: 'Create',
		onConfirm: ({ values }) => {
			const path = String(values.path ?? '').trim()
			files.value = { ...files.value, [path]: '' }
			selectedPath.value = path
		},
	})
}

function promptForRename() {
	const from = selectedPath.value
	if (!from) return
	const others = paths.value.filter((path) => path !== from)
	dialog.prompt({
		title: 'Rename file',
		fields: [
			{
				name: 'path',
				label: 'File name',
				defaultValue: from,
				required: true,
				validate: (value: string) => webFileNameError(String(value ?? '').trim(), others),
			},
		],
		confirmLabel: 'Rename',
		onConfirm: ({ values }) => {
			const to = String(values.path ?? '').trim()
			const { [from]: content, ...rest } = files.value
			files.value = { ...rest, [to]: content }
			selectedPath.value = to
		},
	})
}

function confirmDelete() {
	const path = selectedPath.value
	if (!path) return
	dialog.danger({
		title: 'Delete file',
		message: `Delete "${path}"? This cannot be undone.`,
		confirmLabel: 'Delete',
		onConfirm: () => {
			files.value = Object.fromEntries(
				Object.entries(files.value).filter(([name]) => name !== path),
			)
			selectedPath.value = homePage(paths.value) ?? paths.value[0] ?? null
		},
	})
}

async function saveBeforeLeave() {
	if (!hasUnsavedEdits() || saveBeforeLeaveFailed) return true
	saveBeforeLeaveFailed = !(await save())
	return !saveBeforeLeaveFailed
}

onBeforeRouteLeave(saveBeforeLeave)
onBeforeLogout(saveBeforeLeave)

function warnBeforeUnload(event: BeforeUnloadEvent) {
	if (hasUnsavedEdits()) event.preventDefault()
}

onMounted(() => window.addEventListener('beforeunload', warnBeforeUnload))
onBeforeUnmount(() => {
	clearTimeout(autosaveTimer)
	clearTimeout(previewTimer)
	window.removeEventListener('beforeunload', warnBeforeUnload)
})
</script>
