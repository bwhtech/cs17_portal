import { useSession } from '@/composables/useSession'
import type { CS17Project, ProjectType } from '@/types'

const EDITOR_PATHS: Record<ProjectType, string> = { Scratch: 'edit', Python: 'code', Web: 'web' }

export function useProjectsPath(): string {
	const { isFaculty } = useSession()
	return isFaculty.value ? '/faculty/projects' : '/projects'
}

export function projectEditorPath(
	projectsPath: string,
	project: Pick<CS17Project, 'name' | 'project_type'>,
): string {
	return `${projectsPath}/${project.name}/${EDITOR_PATHS[project.project_type]}`
}
