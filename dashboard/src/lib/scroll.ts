/** Scrolls only when a part of the element is outside the view. */
export function bringIntoView(element: HTMLElement | null, block: 'start' | 'nearest' = 'nearest') {
	const isStill = window.matchMedia('(prefers-reduced-motion: reduce)').matches
	element?.scrollIntoView({ block, behavior: isStill ? 'auto' : 'smooth' })
}
