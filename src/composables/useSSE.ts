import { ref, onMounted, onUnmounted } from 'vue'
import { invoke } from '@tauri-apps/api/core'
import type { ServerStatusResponse, LogEntry } from '@/api/types'

export function useServer() {
  const status = ref<ServerStatusResponse>({ status: 'stopped', port: 0 })
  const logs = ref<LogEntry[]>([])
  const isLoading = ref(false)
  let pollInterval: ReturnType<typeof setInterval> | null = null

  async function startServer(port?: number) {
    isLoading.value = true
    try {
      const resultPort = await invoke<number>('start_server', {
        config: {
          binaryPath: 'opencode',
          port: port || 0,
          workingDir: null,
          envVars: [],
          autoRestart: true,
          maxRestartAttempts: 5,
        },
      })
      status.value = { status: 'running', port: resultPort }
    } catch (error) {
      status.value = { status: 'failed', port: 0, message: String(error) }
    } finally {
      isLoading.value = false
    }
  }

  async function stopServer() {
    isLoading.value = true
    try {
      await invoke('stop_server')
      status.value = { status: 'stopped', port: 0 }
    } catch (error) {
      console.error('Failed to stop server:', error)
    } finally {
      isLoading.value = false
    }
  }

  async function restartServer() {
    isLoading.value = true
    try {
      const port = await invoke<number>('restart_server')
      status.value = { status: 'running', port }
    } catch (error) {
      status.value = { status: 'failed', port: 0, message: String(error) }
    } finally {
      isLoading.value = false
    }
  }

  async function refreshStatus() {
    try {
      status.value = await invoke<ServerStatusResponse>('get_server_status')
    } catch (error) {
      console.error('Failed to get server status:', error)
    }
  }

  async function refreshLogs() {
    try {
      logs.value = await invoke<LogEntry[]>('get_server_logs')
    } catch (error) {
      console.error('Failed to get server logs:', error)
    }
  }

  onMounted(() => {
    refreshStatus()
    pollInterval = setInterval(refreshStatus, 5000)
  })

  onUnmounted(() => {
    if (pollInterval) clearInterval(pollInterval)
  })

  return {
    status,
    logs,
    isLoading,
    startServer,
    stopServer,
    restartServer,
    refreshStatus,
    refreshLogs,
  }
}
