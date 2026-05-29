export interface ServerStatusResponse {
  status: 'stopped' | 'starting' | 'running' | 'stopping' | 'failed'
  port: number
  message?: string
}

export interface LogEntry {
  timestamp: string
  level: string
  message: string
}

export interface SystemInfo {
  os: string
  arch: string
  hostname: string
}
