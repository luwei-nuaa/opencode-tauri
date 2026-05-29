import type { Session, Message, ToolCall, FileOperation } from '@/stores/session'

interface SendMessageOptions {
  onChunk: (chunk: string) => void
  onToolCall: (toolCall: ToolCall) => void
  onFileOperation: (operation: FileOperation) => void
  onComplete: () => void
  onError: (error: string) => void
}

class ApiClient {
  private baseUrl = 'http://localhost:3000'
  private eventSource: EventSource | null = null

  setBaseUrl(url: string) {
    this.baseUrl = url
  }

  private async request<T>(
    path: string,
    options: RequestInit = {}
  ): Promise<T> {
    const response = await fetch(`${this.baseUrl}${path}`, {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    })

    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`)
    }

    return response.json()
  }

  async getSessions(): Promise<Session[]> {
    try {
      return await this.request<Session[]>('/api/sessions')
    } catch {
      // Return empty array if server not yet connected
      return []
    }
  }

  async getSession(id: string): Promise<Session> {
    return this.request<Session>(`/api/sessions/${id}`)
  }

  async sendMessage(
    sessionId: string,
    content: string,
    options: SendMessageOptions
  ): Promise<void> {
    // Use SSE for streaming response
    const response = await fetch(`${this.baseUrl}/api/sessions/${sessionId}/messages`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content, stream: true }),
    })

    if (!response.ok) {
      options.onError(`HTTP ${response.status}`)
      return
    }

    const reader = response.body?.getReader()
    if (!reader) {
      options.onError('No response body')
      return
    }

    const decoder = new TextDecoder()
    let buffer = ''

    try {
      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6)
            if (data === '[DONE]') {
              options.onComplete()
              return
            }

            try {
              const event = JSON.parse(data)

              switch (event.type) {
                case 'content':
                  options.onChunk(event.content)
                  break
                case 'tool_call':
                  options.onToolCall(event.tool_call as ToolCall)
                  break
                case 'file_operation':
                  options.onFileOperation(event.file_operation as FileOperation)
                  break
                case 'error':
                  options.onError(event.message)
                  break
              }
            } catch {
              // Non-JSON data, treat as raw content
              options.onChunk(data)
            }
          }
        }
      }
    } catch (error) {
      options.onError(error instanceof Error ? error.message : 'Unknown error')
    }

    options.onComplete()
  }

  async shareSession(sessionId: string): Promise<{ shareUrl: string }> {
    return this.request<{ shareUrl: string }>(`/api/sessions/${sessionId}/share`, {
      method: 'POST',
    })
  }

  async getModels(): Promise<Array<{ id: string; name: string; provider: string }>> {
    return this.request('/api/models')
  }

  async updateConfig(config: Record<string, any>): Promise<void> {
    await this.request('/api/config', {
      method: 'PUT',
      body: JSON.stringify(config),
    })
  }

  // SSE connection for real-time updates
  connectSSE(onMessage: (event: MessageEvent) => void) {
    this.disconnectSSE()
    this.eventSource = new EventSource(`${this.baseUrl}/api/events`)
    this.eventSource.onmessage = onMessage
    this.eventSource.onerror = () => {
      // Auto-reconnect after delay
      setTimeout(() => this.connectSSE(onMessage), 3000)
    }
  }

  disconnectSSE() {
    if (this.eventSource) {
      this.eventSource.close()
      this.eventSource = null
    }
  }
}

export const apiClient = new ApiClient()
export type { SendMessageOptions }
