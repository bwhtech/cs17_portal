<template>
	<svg viewBox="0 0 220 204" aria-hidden="true" fill="none">
		<defs>
			<linearGradient :id="plumage" x1=".3" y1="0" x2=".6" y2="1">
				<stop stop-color="#86f2cd" />
				<stop offset=".65" stop-color="#39ceb1" />
				<stop offset="1" stop-color="#10a699" />
			</linearGradient>
		</defs>
		<!-- Headband and the far side of the ear cushions -->
		<path d="M37 99C28 -14 192 -14 183 99" stroke="#262447" stroke-width="14" />
		<path d="M34 88C33 -10 187 -10 186 88" stroke="#8274ed" stroke-width="5" />
		<rect x="17" y="71" width="186" height="51" rx="22" fill="#28264c" />
		<path d="M79 167l-5 21q0 7 8 4l13-8 3-16m22 0 8 21q3 7 9 2l8-10-4-16" fill="#f29731" />
		<path
			d="M45 95C45 56 70 30 110 30S175 56 175 95C175 116 188 130 175 152C151 194 69 194 45 152C32 130 45 116 45 95"
			:fill="`url(#${plumage})`"
		/>
		<path d="M98 39C76 25 86 13 109 33C105 6 135 12 118 36" fill="#80f1c9" />
		<path
			d="M61 148C61 124 78 114 66 94C50 58 89 46 110 66C131 46 170 58 154 94C142 114 159 124 159 148C159 186 61 186 61 148"
			fill="#edfff0"
		/>
		<path
			d="M92 138q6 9 12 0m12 0q6 9 12 0m-24 13q6 9 12 0"
			stroke="#bcebd7"
			stroke-width="4"
			stroke-linecap="round"
		/>
		<g
			v-for="side in [1, -1]"
			:key="side"
			:transform="side === 1 ? undefined : 'translate(220 0) scale(-1 1)'"
		>
			<path d="M50 110C24 116 12 163 28 161C40 160 65 134 50 110" fill="#07998f" />
			<path d="M49 110Q29 110 24 150Q50 144 49 110" fill="#15b9a2" />
			<rect x="29" y="63" width="25" height="66" rx="12" fill="#302c58" />
			<rect x="20" y="73" width="18" height="46" rx="9" fill="#7666df" />
			<path d="M26 84v13" stroke="#beb6ff" stroke-width="4" stroke-linecap="round" />
			<ellipse cx="70" cy="106" rx="9" ry="5" fill="#ffa68b" />
			<path
				v-if="asleep"
				d="M72 88q9 10 18 0"
				stroke="#272448"
				stroke-width="5"
				stroke-linecap="round"
			/>
			<g v-else class="eye" fill="#272448">
				<ellipse cx="82" cy="88" rx="7" ry="10" />
				<circle cx="84" cy="84" r="2.4" fill="white" />
			</g>
		</g>
		<path d="M96 105Q110 135 124 105" fill="#f08e24" class="bill" />
		<path d="M96 105Q110 135 124 105" fill="#713039" class="mouth" />
		<path d="M94 103Q110 82 126 103Q127 108 110 112Q93 108 94 103" fill="#ffbe35" />
	</svg>
</template>
<script setup lang="ts">
import { useId } from 'vue'
defineProps<{ asleep?: boolean }>()
const plumage = useId()
</script>
<style scoped>
.bill {
	transform: translateY(var(--open, 0px));
}
.mouth {
	transform-origin: 110px 105px;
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
