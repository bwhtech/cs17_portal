import type { Component } from 'vue'
import MayaBird from './MayaBird.vue'
import OscarBird from './OscarBird.vue'

export type CharacterName = 'Maya' | 'Oscar'
export type Mood = 'asleep' | 'listening' | 'talking' | 'happy'

interface Character {
	avatar: Component
	pronoun: 'She' | 'He'
	/** A frappe-ui colour. Teal is the student's. */
	color: 'violet' | 'orange'
}

export const CHARACTERS: Record<CharacterName, Character> = {
	Maya: { avatar: MayaBird, pronoun: 'She', color: 'violet' },
	Oscar: { avatar: OscarBird, pronoun: 'He', color: 'orange' },
}
