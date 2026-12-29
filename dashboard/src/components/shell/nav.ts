/**
 * The sidebar and the mobile nav both read this. Student and faculty differ
 * only in their rows, so there is one shell over one config rather than the
 * two near-identical sidebars the React app carried.
 */

export interface NavItem {
	label: string
	icon: string
	/** An in-app route. Mutually exclusive with `href`. */
	to?: string
	/** An external destination, opened in a new tab. */
	href?: string
	/** Match only this exact path, for a section root like `/` or `/faculty`. */
	exact?: boolean
}

export interface NavSection {
	label: string
	items: NavItem[]
}

export interface NavConfig {
	sections: NavSection[]
	/** Rendered below a divider, apart from the sections. */
	announcements?: NavItem
	/** The four tabs of the mobile nav; the fifth is the profile sheet. */
	mobile: NavItem[]
}

const CHAT_URL = 'https://portal.cs17.org/raven/CS17'
const INBOX_URL = 'https://inbox.cs17.org'
const COURSES_URL = '/lms/courses'

const student: NavConfig = {
	sections: [
		{
			label: 'Workspace',
			items: [
				{ label: 'Dashboard', icon: 'lucide-layout-dashboard', to: '/', exact: true },
				{ label: 'Calendar', icon: 'lucide-calendar-days', to: '/calendar' },
				{ label: 'Assignments', icon: 'lucide-clipboard-list', to: '/assignments' },
				{ label: 'English', icon: 'lucide-phone', to: '/english' },
				{ label: 'Exams', icon: 'lucide-timer', to: '/exams' },
				{ label: 'Projects', icon: 'lucide-blocks', to: '/projects' },
				{ label: 'Gallery', icon: 'lucide-images', to: '/gallery' },
				{ label: 'Results', icon: 'lucide-award', to: '/results' },
			],
		},
		{
			label: 'Learning',
			items: [
				{ label: 'Handbook', icon: 'lucide-book-open', href: '/student-handbook' },
				{ label: 'Courses', icon: 'lucide-graduation-cap', href: COURSES_URL },
			],
		},
		{
			label: 'Account',
			items: [
				{ label: 'Open Chat', icon: 'lucide-message-square', href: CHAT_URL },
				{ label: 'Open Inbox', icon: 'lucide-inbox', href: INBOX_URL },
			],
		},
	],
	announcements: { label: 'Announcements', icon: 'lucide-bell', to: '/announcements' },
	mobile: [
		{ label: 'Dashboard', icon: 'lucide-layout-dashboard', to: '/', exact: true },
		{ label: 'Assignments', icon: 'lucide-clipboard-list', to: '/assignments' },
		{ label: 'Projects', icon: 'lucide-blocks', to: '/projects' },
		{ label: 'Alerts', icon: 'lucide-bell', to: '/announcements' },
	],
}

const faculty: NavConfig = {
	sections: [
		{
			label: 'Workspace',
			items: [
				{ label: 'Dashboard', icon: 'lucide-layout-dashboard', to: '/faculty', exact: true },
				{ label: 'Calendar', icon: 'lucide-calendar-days', to: '/faculty/calendar' },
				{ label: 'Assignments', icon: 'lucide-clipboard-list', to: '/faculty/assignments' },
				{ label: 'Exams', icon: 'lucide-timer', to: '/faculty/exams' },
				{ label: 'Results', icon: 'lucide-award', to: '/faculty/results' },
				{ label: 'Viva', icon: 'lucide-mic', to: '/faculty/vivas' },
				{ label: 'Projects', icon: 'lucide-blocks', to: '/faculty/projects' },
				{ label: 'Gallery', icon: 'lucide-images', to: '/faculty/gallery' },
				{ label: 'Reports', icon: 'lucide-chart-column', to: '/faculty/reports' },
				{ label: 'Activity', icon: 'lucide-activity', to: '/faculty/activity' },
			],
		},
		{
			label: 'Resources',
			items: [
				{ label: 'Faculty Handbook', icon: 'lucide-book-open', href: '/teachers-handbook' },
				{ label: 'Courses', icon: 'lucide-graduation-cap', href: COURSES_URL },
			],
		},
		{
			label: 'Account',
			items: [
				{ label: 'Open Chat', icon: 'lucide-message-square', href: CHAT_URL },
				{ label: 'Open Inbox', icon: 'lucide-inbox', href: INBOX_URL },
			],
		},
	],
	announcements: { label: 'Announcements', icon: 'lucide-bell', to: '/faculty/announcements' },
	mobile: [
		{ label: 'Dashboard', icon: 'lucide-layout-dashboard', to: '/faculty', exact: true },
		{ label: 'Assignments', icon: 'lucide-clipboard-list', to: '/faculty/assignments' },
		{ label: 'Projects', icon: 'lucide-blocks', to: '/faculty/projects' },
		{ label: 'Alerts', icon: 'lucide-bell', to: '/faculty/announcements' },
	],
}

const guardian: NavConfig = {
	sections: [
		{
			label: 'Workspace',
			items: [{ label: 'Dashboard', icon: 'lucide-layout-dashboard', to: '/guardian' }],
		},
	],
	mobile: [{ label: 'Dashboard', icon: 'lucide-layout-dashboard', to: '/guardian' }],
}

export function navConfig(isFaculty: boolean, isGuardian = false): NavConfig {
	if (isGuardian) return guardian
	return isFaculty ? faculty : student
}

/** Whether a nav row should read as the current one. */
export function isNavItemActive(item: NavItem, path: string): boolean {
	if (!item.to) return false
	return item.exact ? path === item.to : path.startsWith(item.to)
}
