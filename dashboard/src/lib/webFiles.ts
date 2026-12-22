import { IMAGE_EXTENSIONS } from '@/lib/submissionTypes'

const TEXT_EXTENSIONS = ['.html', '.htm', '.css', '.svg']
const MAX_IMAGE_SIZE = 2 * 1024 * 1024
const MAX_TEXT_SIZE = 512 * 1024

export const WEB_FILE_ACCEPT = [...TEXT_EXTENSIONS, ...IMAGE_EXTENSIONS].join(',')

function hasExtension(path: string, extensions: string[]): boolean {
	return extensions.some((extension) => path.toLowerCase().endsWith(extension))
}

export function isImage(path: string): boolean {
	return hasExtension(path, IMAGE_EXTENSIONS)
}

export function webFileNameError(name: string, taken: string[]): string | null {
	if (!hasExtension(name, TEXT_EXTENSIONS)) return 'End the name with .html or .css.'
	if (!/^[^\\/]+(\/[^\\/]+)*$/.test(name) || /(^|\/)\.\.?(\/|$)/.test(name))
		return 'Use a name like about.html or css/style.css.'
	if (name.length > 140) return 'Keep the name to 140 characters or fewer.'
	return taken.includes(name) ? 'A file with this name is already here.' : null
}

export function uploadPath(file: File): string {
	return file.webkitRelativePath.split('/').slice(1).join('/') || file.name
}

export function uploadError(file: File): string | null {
	const path = uploadPath(file)
	if (isImage(path)) return file.size > MAX_IMAGE_SIZE ? `${path} is larger than 2 MB.` : null
	if (!hasExtension(path, TEXT_EXTENSIONS)) return `${path} is not an HTML, CSS or image file.`
	return file.size > MAX_TEXT_SIZE ? `${path} is larger than 512 KB.` : null
}

export function readWebFile(file: File): Promise<string> {
	if (!isImage(file.name)) return file.text()
	return new Promise((resolve, reject) => {
		const reader = new FileReader()
		reader.onload = () => resolve(String(reader.result))
		reader.onerror = () => reject(reader.error)
		reader.readAsDataURL(file)
	})
}
