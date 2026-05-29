import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { invoke } from '@tauri-apps/api/core'
import { apiClient } from '@/api/client'

export interface Message {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp: string
  toolCalls?: ToolCall[]
  fileOperations?: FileOperation[]
  isStreaming?: boolean
}

export interface ToolCall {
  id: string
  name: string
  input: Record<string, any>
  output?: string
  status: 'pending' | 'running' | 'completed' | 'failed'
}

export interface FileOperation {
  type: 'read' | 'write' | 'edit' | 'delete'
  path: string
  diff?: string
  content?: string
}

export interface Session {
  id: string
  title: string
  agentMode: 'build' | 'plan' | 'general'
  createdAt: string
  updatedAt: string
  messages: Message[]
  projectPath?: string
  isShared: boolean
  shareUrl?: string
}

export const useSessionStore = defineStore('session', () => {
  const sessions = ref<Session[]>([])
  const currentSessionId = ref<string>('')
  const isLoading = ref(false)
  const searchQuery = ref('')
  const filterMode = ref<'all' | 'build' | 'plan' | 'general'>('all')

  const currentSession = computed(() =>
    sessions.value.find((s) => s.id === currentSessionId.value)
  )

  const filteredSessions = computed(() => {
    let result = sessions.value
    if (filterMode.value !== 'all') {
      result = result.filter((s) => s.agentMode === filterMode.value)
    }
    if (searchQuery.value) {
      const q = searchQuery.value.toLowerCase()
      result = result.filter(
        (s) =>
          s.title.toLowerCase().includes(q) ||
          s.messages.some((m) => m.content.toLowerCase().includes(q))
      )
    }
    return result.sort(
      (a, b) => new Date(b.updatedAt).getTime() - new Date(a.updatedAt).getTime()
    )
  })

  async function fetchSessions() {
    isLoading.value = true
    try {
      const data = await apiClient.getSessions()
      sessions.value = data
    } catch (error) {
      console.error('Failed to fetch sessions:', error)
    } finally {
      isLoading.value = false
    }
  }

  function createNewSession(mode: 'build' | 'plan' | 'general' = 'general') {
    const session: Session = {
      id: crypto.randomUUID(),
      title: `New ${mode.charAt(0).toUpperCase() + mode.slice(1)} Session`,
      agentMode: mode,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      messages: [],
      isShared: false,
    }
    sessions.value.unshift(session)
    currentSessionId.value = session.id
    return session.id
  }

  async function sendMessage(content: string) {
    if (!currentSession.value) return

    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: 'user',
      content,
      timestamp: new Date().toISOString(),
    }

    currentSession.value.messages.push(userMessage)
    currentSession.value.updatedAt = new Date().toISOString()

    // Create assistant placeholder
    const assistantMessage: Message = {
      id: crypto.randomUUID(),
      role: 'assistant',
      content: '',
      timestamp: new Date().toISOString(),
      toolCalls: [],
      isStreaming: true,
    }
    currentSession.value.messages.push(assistantMessage)

    try {
      await apiClient.sendMessage(currentSession.value.id, content, {
        onChunk: (chunk) => {
          if (currentSession.value) {
            const msg = currentSession.value.messages.find(
              (m) => m.id === assistantMessage.id
            )
            if (msg) {
              msg.content += chunk
            }
          }
        },
        onToolCall: (toolCall) => {
          if (currentSession.value) {
            const msg = currentSession.value.messages.find(
              (m) => m.id === assistantMessage.id
            )
            if (msg) {
              msg.toolCalls?.push(toolCall)
            }
          }
        },
        onFileOperation: (operation) => {
          if (currentSession.value) {
            const msg = currentSession.value.messages.find(
              (m) => m.id === assistantMessage.id
            )
            if (msg) {
              msg.fileOperations?.push(operation)
            }
          }
        },
        onComplete: () => {
          if (currentSession.value) {
            const msg = currentSession.value.messages.find(
              (m) => m.id === assistantMessage.id
            )
            if (msg) {
              msg.isStreaming = false
              currentSession.value.updatedAt = new Date().toISOString()
            }
          }
        },
        onError: (error) => {
          if (currentSession.value) {
            const msg = currentSession.value.messages.find(
              (m) => m.id === assistantMessage.id
            )
            if (msg) {
              msg.content = `Error: ${error}`
              msg.isStreaming = false
            }
          }
        },
      })
    } catch (error) {
      console.error('Failed to send message:', error)
      const msg = currentSession.value.messages.find(
        (m) => m.id === assistantMessage.id
      )
      if (msg) {
        msg.content = `Failed to get response: ${error}`
        msg.isStreaming = false
      }
    }
  }

  async function shareSession(sessionId: string) {
    try {
      const result = await apiClient.shareSession(sessionId)
      const session = sessions.value.find((s) => s.id === sessionId)
      if (session) {
        session.isShared = true
        session.shareUrl = result.shareUrl
      }
    } catch (error) {
      console.error('Failed to share session:', error)
    }
  }

  function deleteSession(sessionId: string) {
    sessions.value = sessions.value.filter((s) => s.id !== sessionId)
    if (currentSessionId.value === sessionId) {
      currentSessionId.value = sessions.value[0]?.id || ''
    }
  }

  function confirmToolCall(sessionId: string, toolCallId: string, approved: boolean) {
    const session = sessions.value.find((s) => s.id === sessionId)
    if (session) {
      const msg = session.messages.find((m) =>
        m.toolCalls?.some((tc) => tc.id === toolCallId)
      )
      if (msg) {
        const tc = msg.toolCalls?.find((tc) => tc.id === toolCallId)
        if (tc) {
          tc.status = approved ? 'completed' : 'failed'
        }
      }
    }
  }

  async function exportSession(sessionId: string, format: 'markdown' | 'json' | 'html' = 'markdown') {
    const session = sessions.value.find((s) => s.id === sessionId)
    if (!session) return

    try {
      const content = await invoke('export_session', {
        sessionId: session.id,
        messages: session.messages,
        options: {
          format,
          includeMetadata: true,
          includeToolCalls: true,
          includeFileDiffs: true,
        },
      })
      return content as string
    } catch (error) {
      console.error('Failed to export session:', error)
    }
  }

  return {
    sessions,
    currentSessionId,
    isLoading,
    searchQuery,
    filterMode,
    currentSession,
    filteredSessions,
    fetchSessions,
    createNewSession,
    sendMessage,
    shareSession,
    deleteSession,
    confirmToolCall,
    exportSession,
  }
})
