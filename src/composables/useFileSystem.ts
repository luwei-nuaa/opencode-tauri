import { ref } from 'vue'
import { invoke } from '@tauri-apps/api/core'

export function useFileSystem() {
  const isLoading = ref(false)

  async function openDirectory(): Promise<string | null> {
    isLoading.value = true
    try {
      const { open } = await import('@tauri-apps/plugin-dialog')
      const selected = await open({
        directory: true,
        multiple: false,
        title: 'Select Project Directory',
      })
      return selected as string | null
    } catch (error) {
      console.error('Failed to open directory dialog:', error)
      return null
    } finally {
      isLoading.value = false
    }
  }

  async function saveFileDialog(
    defaultName: string = 'session.md',
    filters?: Array<{ name: string; extensions: string[] }>
  ): Promise<string | null> {
    try {
      const { save } = await import('@tauri-apps/plugin-dialog')
      const path = await save({
        defaultPath: defaultName,
        filters: filters || [
          { name: 'Markdown', extensions: ['md'] },
          { name: 'JSON', extensions: ['json'] },
          { name: 'HTML', extensions: ['html'] },
        ],
      })
      return path as string | null
    } catch (error) {
      console.error('Failed to save file:', error)
      return null
    }
  }

  async function readFile(path: string): Promise<string> {
    const { readTextFile } = await import('@tauri-apps/plugin-fs')
    return readTextFile(path)
  }

  async function writeFile(path: string, content: string): Promise<void> {
    const { writeTextFile } = await import('@tauri-apps/plugin-fs')
    return writeTextFile(path, content)
  }

  async function fileExists(path: string): Promise<boolean> {
    try {
      const { exists } = await import('@tauri-apps/plugin-fs')
      return await exists(path)
    } catch {
      return false
    }
  }

  return {
    isLoading,
    openDirectory,
    saveFileDialog,
    readFile,
    writeFile,
    fileExists,
  }
}
