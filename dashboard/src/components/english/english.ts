import type { CharacterName, FriendName } from './characters'

export interface EnglishCallRow {
	name: string
	scenario: string
	status: 'In Progress' | 'Reviewing' | 'Done'
	started_at: string
	duration: number | null
	level: string
	homework_total: number
	homework_done: number
	/** Only faculty get these two. */
	concern?: string | null
	suggested_level?: string | null
}

/** What a student can open beside the talk. */
export type CallNote = 'story' | 'transcript'

/** A line without a role is told by the tutor. */
export interface StoryLine {
	role: string | null
	text: string
}

/** The person the student talks to in the call, and who the student is then. */
export interface Scene {
	role: string
	student_role: string
	look: FriendName
}

export interface EnglishScenario {
	name: string
	title: string
	character: CharacterName
	story: StoryLine[]
	has_audio: boolean
	scene: Scene | null
}

export interface MyEnglish {
	state: 'not_set_up' | 'closed' | 'done' | 'too_many_tries' | 'open'
	opens_at: string
	closes_at: string
	max_minutes: number
	scenario: EnglishScenario | null
	calls: EnglishCallRow[]
	progress: { calls: number; minutes: number; phrases: number; sentences: number }
}

export interface HomeworkLine {
	name: string
	kind: 'Say' | 'Write'
	sentence: string
	meaning: string | null
	pieces: { text: string; meaning: string }[]
	has_audio: boolean
	answer: string | null
	has_answer_audio: boolean
	feedback: string | null
	tries: number
	is_done: boolean
	/** Of the last answer. A step can be done without one. */
	is_right: boolean
}

export interface EnglishCallDetail extends EnglishCallRow {
	character: CharacterName
	/** The person the tutor played, if there was a scene. */
	partner: string | null
	has_recording: boolean
	transcript: { role: 'user' | 'agent'; is_partner: boolean; text: string; at: number }[]
	praise: string | null
	corrections: { said: string; better: string; why: string }[]
	words: { word: string; meaning: string }[]
	homework: HomeworkLine[]
}

const METHOD_URL = '/api/v2/method/cs17_portal.english_call'

export const storyAudioUrl = (scenario: string) =>
	`${METHOD_URL}.play_story?scenario=${encodeURIComponent(scenario)}`

export const recordingUrl = (call: string) =>
	`${METHOD_URL}.play_recording?call=${encodeURIComponent(call)}`

export const HOMEWORK_URL = '/api/v2/method/cs17_portal.english_homework'

/** `tries` makes a new answer load again. The tutor's sentence stays the same. */
export function homeworkAudioUrl(call: string, line: HomeworkLine, whose: 'tutor' | 'student') {
	const params = new URLSearchParams({ call, line: line.name, whose })
	if (whose === 'student') params.set('tries', String(line.tries))
	return `${HOMEWORK_URL}.play_line?${params}`
}

export const isBeingSaved = (call: { status: string }) => call.status !== 'Done'

export function clock(seconds: number): string {
	return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`
}
