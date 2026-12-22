import type { ArchiveEntry } from '@/lib/archive'

export type WebFile = Pick<ArchiveEntry, 'path' | 'preview' | 'content'>

export interface WebPage {
	html: string
	problems: string[]
}

const CSP = [
	"default-src 'none'",
	"style-src 'unsafe-inline' data: https:",
	'img-src data: https:',
	'font-src data: https:',
	'media-src https:',
].join('; ')

const bridge = `
addEventListener('click', (event) => {
	const link = event.target.closest('a[href], area[href]')
	if (!link) return
	const href = link.getAttribute('href').trim()
	if (/^(https?:)?\\/\\//i.test(href)) return
	event.preventDefault()
	if (!href.startsWith('#')) return parent.postMessage({ href }, '*')
	const id = decodeURIComponent(href.slice(1))
	const target = document.getElementById(id) ?? document.getElementsByName(id)[0]
	if (target) target.scrollIntoView()
	else if (!id || id === 'top') scrollTo(0, 0)
})
addEventListener('scroll', () => parent.postMessage({ scroll: [scrollX, scrollY] }, '*'))
addEventListener('message', ({ source, data }) => {
	if (source === parent) scrollTo(...data.scroll)
})`

export function isWebPage(path: string): boolean {
	return /\.html?$/i.test(path)
}

export function homePage(paths: string[]): string | null {
	const pages = paths.filter(isWebPage)
	const indexes = pages.filter((path) => /(^|\/)index\.html?$/i.test(path))
	const depth = (path: string) => path.split('/').length
	return (indexes.length ? indexes : pages).sort((a, b) => depth(a) - depth(b))[0] ?? null
}

export function resolvePath(from: string, href: string): string | null {
	if (/^([a-z][a-z\d+.-]*:|\/\/)/i.test(href)) return null
	const base = `http://site/${from.split('/').map(encodeURIComponent).join('/')}`
	try {
		return decodeURIComponent(new URL(href, base).pathname.slice(1))
	} catch {
		return null
	}
}

/**
 * Turns one page of a student's site into a document for a sandboxed iframe:
 * its stylesheets and images are put inside it, since the frame cannot reach
 * the portal. Student scripts never run; the CSP allows only the bridge.
 */
export function buildWebPage(files: WebFile[], page: string): WebPage {
	const byPath = new Map(files.map((file) => [file.path, file]))
	const problems = new Set<string>()

	function dataUrl(from: string, href: string, parents: string[] = []): string | null {
		const path = resolvePath(from, href.trim())
		if (!path || !href.trim() || href.trim().startsWith('#')) return null
		const file = byPath.get(path)
		if (!file) problems.add(`${path} is not in the files`)
		else if (file.content === null) problems.add(`${path} cannot be shown here`)
		if (!file || file.content === null || parents.includes(path)) return 'data:,'
		if (file.preview === 'image') return file.content
		if (/\.css$/i.test(path)) {
			const css = inlineCss(file.content, path, [...parents, path])
			return `data:text/css;charset=utf-8,${encodeURIComponent(css)}`
		}
		const type = /\.svg$/i.test(path) ? 'image/svg+xml' : 'text/plain'
		return `data:${type};charset=utf-8,${encodeURIComponent(file.content)}`
	}

	function inlineCss(css: string, from: string, parents: string[] = []): string {
		return css
			.replace(/\/\*[\s\S]*?\*\//g, '')
			.replace(/@import\s+(['"])(.*?)\1/gi, '@import url("$2")')
			.replace(/url\(\s*(['"]?)(.*?)\1\s*\)/gi, (match, _quote, href) => {
				const url = dataUrl(from, href, parents)
				return url ? `url("${url}")` : match
			})
	}

	const doc = new DOMParser().parseFromString(byPath.get(page)?.content ?? '', 'text/html')
	if (doc.querySelector('script')) problems.add('JavaScript does not run here')
	if (doc.querySelector('iframe, embed, object')) problems.add('Embedded pages are not shown here')
	doc.querySelectorAll('script, base, meta[http-equiv]').forEach((element) => element.remove())
	doc.querySelectorAll('[src]:not(iframe, embed), link[href]').forEach((element) => {
		const attribute = element.localName === 'link' ? 'href' : 'src'
		const url = dataUrl(page, element.getAttribute(attribute) ?? '')
		if (url) element.setAttribute(attribute, url)
	})
	doc.querySelectorAll('style').forEach((style) => {
		style.textContent = inlineCss(style.textContent ?? '', page)
	})
	doc.querySelectorAll('[style]').forEach((element) => {
		element.setAttribute('style', inlineCss(element.getAttribute('style') ?? '', page))
	})
	doc.querySelectorAll('a[href], area[href]').forEach((link) => {
		if (!/^\s*(https?:)?\/\//i.test(link.getAttribute('href') ?? '')) return
		link.setAttribute('target', '_blank')
		link.setAttribute('rel', 'noopener noreferrer')
	})

	const nonce = crypto.getRandomValues(new Uint32Array(4)).join('')
	return {
		html: `${doc.doctype ? '<!doctype html>' : ''}<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="${CSP}; script-src 'nonce-${nonce}'"><meta name="referrer" content="no-referrer"><script nonce="${nonce}">${bridge}</script>${doc.documentElement.outerHTML}`,
		problems: [...problems],
	}
}
