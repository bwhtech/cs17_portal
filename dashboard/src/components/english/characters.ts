import type { Component } from 'vue'
import BearFriend from './BearFriend.vue'
import CatFriend from './CatFriend.vue'
import ElephantFriend from './ElephantFriend.vue'
import FoxFriend from './FoxFriend.vue'
import MayaBird from './MayaBird.vue'
import OscarBird from './OscarBird.vue'

export type CharacterName = 'Maya' | 'Oscar'
export type Mood = 'asleep' | 'listening' | 'talking' | 'happy'

interface Character {
	avatar: Component
	/** A frappe-ui colour. Teal is the student's. */
	color: 'violet' | 'orange'
}

export const CHARACTERS: Record<CharacterName, Character> = {
	Maya: { avatar: MayaBird, color: 'violet' },
	Oscar: { avatar: OscarBird, color: 'orange' },
}

/** Lets everything inside an element use the speaker's colour. */
export const tutorColor = (color: string) => ({ '--tutor': `var(--ink-${color}-7)` })

/** The people in the stories. A voice has one of these looks, and the tutor plays them. */
export type FriendName = 'Cat' | 'Fox' | 'Elephant' | 'Bear'

export interface Friend {
	avatar: Component
	color: 'pink' | 'green' | 'purple' | 'blue'
}

export const FRIENDS: Record<FriendName, Friend> = {
	Cat: { avatar: CatFriend, color: 'pink' },
	Fox: { avatar: FoxFriend, color: 'green' },
	Elephant: { avatar: ElephantFriend, color: 'purple' },
	Bear: { avatar: BearFriend, color: 'blue' },
}
