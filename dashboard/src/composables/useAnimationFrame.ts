import { onBeforeUnmount, onMounted } from 'vue'

/** Runs `draw` before every paint while the component is on the page. */
export function useAnimationFrame(draw: (time: number) => void) {
	let frame = 0

	function next(time: number) {
		draw(time)
		frame = requestAnimationFrame(next)
	}

	onMounted(() => (frame = requestAnimationFrame(next)))
	onBeforeUnmount(() => cancelAnimationFrame(frame))
}
