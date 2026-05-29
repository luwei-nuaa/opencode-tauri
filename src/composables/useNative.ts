import { ref } from 'vue'
import { invoke } from '@tauri-apps/api/core'

export function useNative() {
  const isNotificationSupported = ref(true)

  async function sendNotification(title: string, body: string, sessionId?: string) {
    try {
      const { sendNotification: tauriSend } = await import('@tauri-apps/plugin-notification')
      tauriSend({
        title,
        body,
      })
    } catch (error) {
      console.error('Failed to send notification:', error)
      isNotificationSupported.value = false
    }
  }

  async function checkPortAvailable(port: number): Promise<boolean> {
    try {
      return await invoke<boolean>('check_port_available', { port })
    } catch {
      return false
    }
  }

  async function findAvailablePort(basePort: number = 3000): Promise<number> {
    try {
      return await invoke<number>('find_available_port', { basePort })
    } catch {
      return 0
    }
  }

  async function getSystemInfo() {
    try {
      return await invoke<{ os: string; arch: string; hostname: string }>('get_system_info')
    } catch {
      return { os: 'unknown', arch: 'unknown', hostname: 'unknown' }
    }
  }

  return {
    isNotificationSupported,
    sendNotification,
    checkPortAvailable,
    findAvailablePort,
    getSystemInfo,
  }
}
