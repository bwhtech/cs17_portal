import type { Component } from 'vue'
import KabirBird from './KabirBird.vue'
import MayaBird from './MayaBird.vue'

export type CharacterName = 'Maya' | 'Kabir'
export type Mood = 'asleep' | 'listening' | 'talking' | 'happy'

interface Character {
	avatar: Component
	pronoun: 'She' | 'He'
	/** A frappe-ui colour. Teal is the student's. */
	color: 'violet' | 'orange'
}

export const CHARACTERS: Record<CharacterName, Character> = {
	Maya: { avatar: MayaBird, pronoun: 'She', color: 'violet' },
	Kabir: { avatar: KabirBird, pronoun: 'He', color: 'orange' },
}
