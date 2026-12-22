<template>
	<div>
		<CodeEditor v-model="code" :extensions="extensions">
			<CodeEditorContent class="h-full" />
		</CodeEditor>
	</div>
</template>

<script setup lang="ts">
import { computed, shallowRef } from 'vue'
import { EditorView } from '@codemirror/view'
import { CodeEditor, CodeEditorContent, CodeKit, loadLanguage } from 'frappe-ui/code-editor'

const code = defineModel<string>({ required: true })

const props = defineProps<{ path: string }>()

const isStylesheet = props.path.toLowerCase().endsWith('.css')

const kit = CodeKit.configure({
	lineNumbers: {},
	autocompletion: false,
	placeholder: isStylesheet ? 'Write your CSS here' : 'Write your HTML here',
})

const language = shallowRef<Awaited<ReturnType<typeof loadLanguage>>>(null)
loadLanguage(isStylesheet ? 'css' : 'html').then((extension) => {
	language.value = extension
})

const extensions = computed(() => [kit, EditorView.lineWrapping, language.value ?? []])
</script>
