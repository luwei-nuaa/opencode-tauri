import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { invoke } from '@tauri-apps/api/core'

export interface FileNode {
  name: string
  path: string
  isDir: boolean
  children?: FileNode[]
  size?: number
  modified?: string
  isExpanded?: boolean
}

export interface RecentProject {
  id: string
  name: string
  path: string
  lastOpened: string
}

export interface GitStatus {
  modified: string[]
  added: string[]
  deleted: string[]
  untracked: string[]
}

export const useWorkspaceStore = defineStore('workspace', () => {
  const projectPath = ref('')
  const projectName = ref('')
  const fileTree = ref<FileNode | null>(null)
  const selectedFile = ref<string | null>(null)
  const fileContent = ref<string | null>(null)
  const recentProjects = ref<RecentProject[]>([])
  const gitStatus = ref<GitStatus | null>(null)
  const isLoading = ref(false)
  const expandedPaths = ref<Set<string>>(new Set())

  const hasProject = computed(() => !!projectPath.value)

  async function openProject(path?: string) {
    isLoading.value = true
    try {
      let projectDir = path
      if (!projectDir) {
        // Use Tauri dialog to pick a directory
        const { open } = await import('@tauri-apps/plugin-dialog')
        const selected = await open({
          directory: true,
          multiple: false,
          title: 'Select Project Directory',
        })
        if (!selected) return
        projectDir = selected as string
      }

      projectPath.value = projectDir
      projectName.value = projectDir.split('/').pop() || 'Unknown'

      // Load file tree via Tauri command
      const tree = await invoke<FileNode>('open_project_directory', {
        path: projectDir,
        depth: 2,
      })
      fileTree.value = tree

      // Add to recent projects
      await invoke('add_recent_project', {
        name: projectName.value,
        path: projectDir,
      })

      // Load git status
      await loadGitStatus()
    } catch (error) {
      console.error('Failed to open project:', error)
    } finally {
      isLoading.value = false
    }
  }

  async function loadRecentProjects() {
    try {
      const projects = await invoke<RecentProject[]>('get_recent_projects')
      recentProjects.value = projects
    } catch (error) {
      console.error('Failed to load recent projects:', error)
    }
  }

  async function openFile(filePath: string) {
    selectedFile.value = filePath
    try {
      const { readTextFile } = await import('@tauri-apps/plugin-fs')
      fileContent.value = await readTextFile(filePath)
    } catch (error) {
      console.error('Failed to open file:', error)
      fileContent.value = null
    }
  }

  async function saveFile(filePath: string, content: string) {
    try {
      const { writeTextFile } = await import('@tauri-apps/plugin-fs')
      await writeTextFile(filePath, content)
      fileContent.value = content
    } catch (error) {
      console.error('Failed to save file:', error)
    }
  }

  function toggleNode(path: string) {
    if (expandedPaths.value.has(path)) {
      expandedPaths.value.delete(path)
    } else {
      expandedPaths.value.add(path)
    }
  }

  async function loadGitStatus() {
    if (!projectPath.value) return
    try {
      // This would typically call git status through the OpenCode backend
      // For now, we use a simplified placeholder
      gitStatus.value = {
        modified: [],
        added: [],
        deleted: [],
        untracked: [],
      }
    } catch (error) {
      console.error('Failed to load git status:', error)
    }
  }

  async function removeRecentProject(id: string) {
    try {
      await invoke('remove_recent_project', { id })
      recentProjects.value = recentProjects.value.filter((p) => p.id !== id)
    } catch (error) {
      console.error('Failed to remove recent project:', error)
    }
  }

  return {
    projectPath,
    projectName,
    fileTree,
    selectedFile,
    fileContent,
    recentProjects,
    gitStatus,
    isLoading,
    expandedPaths,
    hasProject,
    openProject,
    loadRecentProjects,
    openFile,
    saveFile,
    toggleNode,
    loadGitStatus,
    removeRecentProject,
  }
})
