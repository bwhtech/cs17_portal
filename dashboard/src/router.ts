import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { shellScrollContainer } from 'frappe-ui'
import { useSession } from '@/composables/useSession'

const routes: RouteRecordRaw[] = [
	// Student
	{ path: '/', name: 'Dashboard', component: () => import('@/pages/DashboardPage.vue') },
	{
		path: '/calendar',
		name: 'Calendar',
		component: () => import('@/pages/TimetablePage.vue'),
	},
	{
		path: '/assignments',
		name: 'Assignments',
		component: () => import('@/pages/AssignmentsPage.vue'),
	},
	{
		path: '/assignments/:assignmentId/submission',
		name: 'AssignmentDetail',
		component: () => import('@/pages/AssignmentDetailPage.vue'),
		props: true,
	},
	{ path: '/exams', name: 'Exams', component: () => import('@/pages/ExamsPage.vue') },
	{
		path: '/exams/:examId',
		name: 'ExamDetail',
		component: () => import('@/pages/ExamPage.vue'),
		props: true,
	},
	{ path: '/projects', name: 'Projects', component: () => import('@/pages/ProjectsPage.vue') },
	{ path: '/gallery', name: 'Gallery', component: () => import('@/pages/GalleryPage.vue') },
	{
		path: '/projects/:id/edit',
		name: 'ProjectEditor',
		component: () => import('@/pages/ProjectEditorPage.vue'),
		props: true,
	},
	{
		path: '/projects/:id/code',
		name: 'PythonEditor',
		component: () => import('@/pages/PythonEditorPage.vue'),
		props: true,
	},
	{
		path: '/projects/:id/web',
		name: 'WebEditor',
		component: () => import('@/pages/WebEditorPage.vue'),
		props: true,
	},
	{ path: '/english', name: 'English', component: () => import('@/pages/EnglishPage.vue') },
	{ path: '/results', name: 'Results', component: () => import('@/pages/ResultsPage.vue') },
	{
		path: '/results/:resultId',
		name: 'ResultDetail',
		component: () => import('@/pages/ResultDetailPage.vue'),
		props: true,
	},
	{
		path: '/announcements',
		name: 'Announcements',
		component: () => import('@/pages/AnnouncementsPage.vue'),
	},

	// Faculty
	{
		path: '/faculty',
		name: 'FacultyDashboard',
		component: () => import('@/pages/FacultyDashboardPage.vue'),
	},
	{
		path: '/faculty/calendar',
		name: 'FacultyCalendar',
		component: () => import('@/pages/TimetablePage.vue'),
	},
	{
		path: '/faculty/assignments',
		name: 'FacultyAssignments',
		component: () => import('@/pages/FacultyAssignmentsPage.vue'),
	},
	{
		path: '/faculty/assignments/:assignmentId',
		name: 'FacultyAssignmentDetail',
		component: () => import('@/pages/FacultyAssignmentDetailPage.vue'),
		props: true,
	},
	{
		path: '/faculty/assignments/:assignmentId/live',
		name: 'FacultyLiveLab',
		component: () => import('@/pages/FacultyLiveLabPage.vue'),
		props: true,
	},
	{
		path: '/faculty/exams',
		name: 'FacultyCodingExams',
		component: () => import('@/pages/FacultyCodingExamsPage.vue'),
	},
	{
		path: '/faculty/exams/:examId',
		name: 'FacultyCodingExam',
		component: () => import('@/pages/FacultyCodingExamPage.vue'),
		props: true,
	},
	{
		path: '/faculty/exams/:examId/live',
		name: 'FacultyExamLive',
		component: () => import('@/pages/FacultyExamLivePage.vue'),
		props: true,
	},
	{
		path: '/faculty/students/:studentId',
		name: 'FacultyStudent',
		component: () => import('@/pages/FacultyStudentPage.vue'),
		props: true,
	},
	{
		path: '/faculty/projects',
		name: 'FacultyProjects',
		component: () => import('@/pages/ProjectsPage.vue'),
	},
	{
		path: '/faculty/gallery',
		name: 'FacultyGallery',
		component: () => import('@/pages/GalleryPage.vue'),
	},
	{
		path: '/faculty/projects/:id/edit',
		name: 'FacultyProjectEditor',
		component: () => import('@/pages/ProjectEditorPage.vue'),
		props: true,
	},
	{
		path: '/faculty/projects/:id/code',
		name: 'FacultyPythonEditor',
		component: () => import('@/pages/PythonEditorPage.vue'),
		props: true,
	},
	{
		path: '/faculty/projects/:id/web',
		name: 'FacultyWebEditor',
		component: () => import('@/pages/WebEditorPage.vue'),
		props: true,
	},
	{
		path: '/faculty/reports',
		name: 'FacultyReports',
		component: () => import('@/pages/FacultyReportsPage.vue'),
	},
	{
		path: '/faculty/activity',
		name: 'FacultyActivity',
		component: () => import('@/pages/FacultyActivityPage.vue'),
	},
	{
		path: '/faculty/announcements',
		name: 'FacultyAnnouncements',
		component: () => import('@/pages/FacultyAnnouncementsPage.vue'),
	},
	{
		path: '/faculty/submissions',
		name: 'FacultySubmissions',
		component: () => import('@/pages/FacultySubmissionsPage.vue'),
	},
	{
		path: '/faculty/submissions/:submissionId',
		name: 'FacultyGrading',
		component: () => import('@/pages/FacultyGradingPage.vue'),
		props: true,
	},
	{
		path: '/faculty/results',
		name: 'FacultyResults',
		component: () => import('@/pages/FacultyResultsPage.vue'),
	},
	{
		path: '/faculty/results/:resultId',
		name: 'FacultyResultDetail',
		component: () => import('@/pages/FacultyResultDetailPage.vue'),
		props: true,
	},
	{
		path: '/faculty/vivas',
		name: 'FacultyVivas',
		component: () => import('@/pages/FacultyVivasPage.vue'),
	},
	{
		path: '/faculty/vivas/:vivaId',
		name: 'FacultyViva',
		component: () => import('@/pages/FacultyVivaPage.vue'),
		props: true,
	},

	// Guardian
	{
		path: '/guardian',
		name: 'GuardianDashboard',
		component: () => import('@/pages/GuardianDashboardPage.vue'),
	},
	{
		path: '/guardian/students/:studentId',
		name: 'GuardianStudent',
		component: () => import('@/pages/GuardianStudentPage.vue'),
		props: true,
	},
	{
		// Hidden sandbox rendering every shared contract. Not linked from anywhere.
		path: '/dev',
		name: 'Dev',
		component: () => import('@/pages/DevPage.vue'),
	},

	// The calendar's first address.
	{ path: '/timetable', redirect: '/calendar' },
	{ path: '/faculty/timetable', redirect: '/faculty/calendar' },
	{ path: '/:pathMatch(.*)*', redirect: '/' },
]

// The shell scrolls, not the window, so vue-router's `savedPosition` is always
// the top. A page loads its list after it mounts, so Back waits for the height.
const savedScrollTops = new Map<string, number>()
let pendingScroll = 0

function scrollShellTo(top: number, giveUpAt = performance.now() + 2000) {
	cancelAnimationFrame(pendingScroll)
	const shell = shellScrollContainer.value
	if (!shell) return
	if (shell.scrollHeight - shell.clientHeight < top && performance.now() < giveUpAt) {
		pendingScroll = requestAnimationFrame(() => scrollShellTo(top, giveUpAt))
	} else {
		shell.scrollTop = top
	}
}

const router = createRouter({
	// The app is mounted at /dashboard by `website_route_rules`.
	history: createWebHistory('/dashboard'),
	routes,
	scrollBehavior: (to, _from, savedPosition) =>
		scrollShellTo(savedPosition ? (savedScrollTops.get(to.fullPath) ?? 0) : 0),
})

router.beforeEach((_to, from) => {
	savedScrollTops.set(from.fullPath, shellScrollContainer.value?.scrollTop ?? 0)
})

/** Whether a path belongs to the faculty tree. */
function isFacultyRoute(path: string): boolean {
	return path === '/faculty' || path.startsWith('/faculty/')
}

function isGuardianRoute(path: string): boolean {
	return path === '/guardian' || path.startsWith('/guardian/')
}

/**
 * Auth and role live here rather than in the layouts, so a page never mounts
 * for someone who should not be looking at it. Boot data is on `window`
 * before the app is created, so this needs no request and never waits.
 */
router.beforeEach((to) => {
	const { isGuest, isFaculty, isGuardian } = useSession()

	if (isGuest.value) {
		// The router's base is stripped from `fullPath`, so it goes back on for
		// the redirect Frappe's login will follow.
		const target = `/dashboard${to.fullPath}`
		window.location.href = `/login?redirect-to=${encodeURIComponent(target)}`
		return false
	}

	// The sandbox renders shared components, so it belongs to neither tree.
	if (to.name === 'Dev') return true

	if (isGuardian.value) return isGuardianRoute(to.path) || '/guardian'
	if (isGuardianRoute(to.path)) return '/'
	if (isFaculty.value && !isFacultyRoute(to.path)) return '/faculty'
	if (!isFaculty.value && isFacultyRoute(to.path)) return '/'
	return true
})

// A lazy chunk that 404s means the deployed build moved under us. Reload once,
// tracked in sessionStorage so a genuinely broken chunk can't loop.
const RELOAD_KEY = 'cs17-chunk-reload'
router.onError((error) => {
	if (!/dynamically imported module|Importing a module script failed/i.test(String(error))) return
	if (sessionStorage.getItem(RELOAD_KEY)) return
	sessionStorage.setItem(RELOAD_KEY, '1')
	window.location.reload()
})
router.isReady().then(() => sessionStorage.removeItem(RELOAD_KEY))

export default router
