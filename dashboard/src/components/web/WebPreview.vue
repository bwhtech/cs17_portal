<template>
	<div class="flex h-full flex-col">
		<iframe
			ref="frame"
			:srcdoc="built.html"
			sandbox="allow-scripts allow-popups allow-popups-to-escape-sandbox"
			:allow="allowAutoplay ? 'autoplay' : undefined"
			:title="`Preview of ${page}`"
			class="min-h-0 w-full flex-1 border-0 bg-white [color-scheme:light]"
			@load="restoreScroll"
		/>
		<ul
			v-if="built.problems.length"
			class="max-h-24 shrink-0 overflow-y-auto border-t border-outline-gray-1 px-4 py-2 text-p-sm text-ink-amber-6"
			aria-label="Problems on this page"
		>
			<li v-for="problem in built.problems" :key="problem" class="break-words">
				{{ problem }}
			</li>
		</ul>
	</div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, useTemplateRef, watch } from 'vue'
import { toast } from 'frappe-ui'
import { buildWebPage, isWebPage, resolvePath, type WebFile } from '@/lib/webPage'

const props = defineProps<{ files: WebFile[]; allowAutoplay?: boolean }>()

const page = defineModel<string>('page', { required: true })

const frame = useTemplateRef('frame')

const built = computed(() => buildWebPage(props.files, page.value))

let scroll = [0, 0]
watch(page, () => (scroll = [0, 0]))

function restoreScroll() {
	frame.value?.contentWindow?.postMessage({ scroll }, '*')
}

function onMessage({ source, data }: MessageEvent) {
	if (!frame.value || source !== frame.value.contentWindow) return
	if (data.scroll) scroll = data.scroll
	if (data.href) openLink(data.href)
}

function openLink(href: string) {
	const path = resolvePath(page.value, href)
	if (!path) return
	if (isWebPage(path) && props.files.some((file) => file.path === path)) page.value = path
	else toast.info(`${path} is not a page in these files.`)
}

function showFullScreen() {
	frame.value?.requestFullscreen().catch(() => toast.error('Could not open full screen.'))
}

defineExpose({ showFullScreen })

onMounted(() => window.addEventListener('message', onMessage))
onBeforeUnmount(() => window.removeEventListener('message', onMessage))
</script>
