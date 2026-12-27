<template>
	<svg viewBox="0 0 220 204" aria-hidden="true" fill="none">
		<defs>
			<linearGradient :id="plumage" x1=".35" y1="0" x2=".6" y2="1">
				<stop stop-color="#ffb553" />
				<stop offset=".6" stop-color="#ed7337" />
				<stop offset="1" stop-color="#ba452d" />
			</linearGradient>
		</defs>
		<path d="M37 99C29 -14 191 -14 183 99" stroke="#222640" stroke-width="14" />
		<path d="M34 88C33 -10 187 -10 186 88" stroke="#619cff" stroke-width="5" />
		<rect x="14" y="75" width="192" height="46" rx="22" fill="#222640" />
		<path d="M73 166l1 21q1 10 10 5l15-14m48-12-1 21q-1 10-10 5l-15-14" fill="#f69726" />
		<path
			d="M110 33Q84 33 51 18Q41 13 44 26L52 58C20 89 36 183 110 183S200 89 168 58L176 26Q179 13 169 18Q136 33 110 33"
			:fill="`url(#${plumage})`"
		/>
		<ellipse cx="110" cy="139" rx="50" ry="38" fill="#ffda91" />
		<path
			d="M88 139l6 8 6-8m20 0 6 8 6-8m-28 15 6 8 6-8"
			stroke="#f4aa55"
			stroke-width="5"
			stroke-linecap="round"
			stroke-linejoin="round"
		/>
		<g
			v-for="side in [1, -1]"
			:key="side"
			:transform="side === 1 ? undefined : 'translate(220 0) scale(-1 1)'"
		>
			<path d="M43 101Q21 129 40 163Q44 170 52 165Q72 153 70 119" fill="#a63b30" />
			<path d="M43 101Q28 127 43 152Q66 143 70 119" fill="#cf5029" />
			<path d="M53 30Q54 59 81 53Z" fill="#d9642f" />
			<circle cx="81" cy="88" r="39" fill="#fff5da" />
			<ellipse cx="68" cy="107" rx="9" ry="5" fill="#ffac83" />
			<path
				v-if="asleep"
				d="M70 88q11 11 22 0"
				stroke="#272448"
				stroke-width="5"
				stroke-linecap="round"
			/>
			<g v-else class="eye" fill="#272448">
				<ellipse cx="81" cy="87" rx="10" ry="12" />
				<circle :cx="81 + side * 3" cy="83" r="3" fill="white" />
			</g>
			<rect x="26" y="67" width="24" height="61" rx="12" fill="#212546" />
			<rect x="15" y="75" width="23" height="45" rx="11" fill="#3876df" />
			<path d="M22 87v12" stroke="#a2d8ff" stroke-width="4" stroke-linecap="round" />
		</g>
		<path d="M96 104Q110 135 124 104" fill="#ed8024" class="bill" />
		<path d="M97 104Q110 135 123 104" fill="#713039" class="mouth" />
		<path d="M95 103Q110 82 125 103Q126 108 110 112Q94 108 95 103" fill="#ffb322" />
		<path d="M193 106Q193 140 156 140" stroke="#252947" stroke-width="5" />
		<rect x="139" y="133" width="23" height="14" rx="7" fill="#272448" />
	</svg>
</template>
<script setup lang="ts">
import { useId } from 'vue'
defineProps<{ asleep?: boolean }>()
const plumage = `kabir-${useId()}`
</script>
<style scoped>
.bill {
	transform-origin: 110px 104px;
	transform: scaleY(calc(1 + var(--open, 0px) / 15px));
}
.mouth {
	transform-origin: 110px 104px;
	transform: scaleY(var(--voice, 0));
}
.eye {
	transform-box: fill-box;
	transform-origin: center;
}
@media (prefers-reduced-motion: no-preference) {
	.eye {
		animation: blink 5s infinite;
	}
}
@keyframes blink {
	0%,
	92%,
	98%,
	100% {
		transform: scaleY(1);
	}
	95% {
		transform: scaleY(0.08);
	}
}
</style>
