import { defineStore } from 'pinia'
import { ref, watch } from 'vue'
import { invoke } from '@tauri-apps/api/core'

export interface ModelProvider {
  id: string
  name: string
  apiKey: string
  baseUrl?: string
  models: ModelInfo[]
}

export interface ModelInfo {
  id: string
  name: string
  provider: string
  contextWindow?: number
  supportsStreaming?: boolean
}

export interface AppSettings {
  theme: 'dark' | 'light' | 'system'
  fontSize: number
  editorFont: string
  defaultAgentMode: 'build' | 'plan' | 'general'
  autoStartServer: boolean
  defaultPort: number
  sendWithEnter: boolean
  showLineNumbers: boolean
  wordWrap: boolean
  toolPermissions: Record<string, 'allow' | 'ask' | 'deny'>
  modelProviders: ModelProvider[]
  activeModel: string
  customShortcuts: Record<string, string>
}

const DEFAULT_SETTINGS: AppSettings = {
  theme: 'dark',
  fontSize: 14,
  editorFont: 'JetBrains Mono',
  defaultAgentMode: 'general',
  autoStartServer: true,
  defaultPort: 3000,
  sendWithEnter: true,
  showLineNumbers: true,
  wordWrap: true,
  toolPermissions: {
    read_file: 'allow',
    write_file: 'ask',
    edit_file: 'ask',
    bash: 'ask',
    grep: 'allow',
    glob: 'allow',
    list_files: 'allow',
    delete_file: 'deny',
  },
  modelProviders: [
    {
      id: 'openai',
      name: 'OpenAI',
      apiKey: '',
      models: [
        { id: 'gpt-4o', name: 'GPT-4o', provider: 'openai', supportsStreaming: true },
        { id: 'gpt-4o-mini', name: 'GPT-4o Mini', provider: 'openai', supportsStreaming: true },
      ],
    },
    {
      id: 'anthropic',
      name: 'Anthropic',
      apiKey: '',
      models: [
        { id: 'claude-4-sonnet', name: 'Claude 4 Sonnet', provider: 'anthropic', supportsStreaming: true },
        { id: 'claude-4-opus', name: 'Claude 4 Opus', provider: 'anthropic', supportsStreaming: true },
      ],
    },
    {
      id: 'google',
      name: 'Google',
      apiKey: '',
      models: [
        { id: 'gemini-2.0-pro', name: 'Gemini 2.0 Pro', provider: 'google', supportsStreaming: true },
      ],
    },
    {
      id: 'ollama',
      name: 'Ollama (Local)',
      apiKey: '',
      baseUrl: 'http://localhost:11434',
      models: [
        { id: 'llama3', name: 'Llama 3', provider: 'ollama', supportsStreaming: true },
        { id: 'codellama', name: 'Code Llama', provider: 'ollama', supportsStreaming: true },
      ],
    },
  ],
  activeModel: 'gpt-4o',
  customShortcuts: {
    toggleWindow: 'Super+Shift+O',
    newSession: 'Super+Shift+N',
  },
}

export const useSettingsStore = defineStore('settings', () => {
  const settings = ref<AppSettings>({ ...DEFAULT_SETTINGS })
  const isLoaded = ref(false)

  function loadSettings() {
    try {
      const saved = localStorage.getItem('opencode-settings')
      if (saved) {
        const parsed = JSON.parse(saved)
        settings.value = { ...DEFAULT_SETTINGS, ...parsed }
      }
    } catch (e) {
      console.error('Failed to load settings:', e)
    }
    isLoaded.value = true
  }

  function saveSettings() {
    try {
      localStorage.setItem('opencode-settings', JSON.stringify(settings.value))
    } catch (e) {
      console.error('Failed to save settings:', e)
    }
  }

  function applyTheme() {
    const theme = settings.value.theme
    if (theme === 'system') {
      const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
      document.documentElement.setAttribute('data-theme', prefersDark ? 'dark' : 'light')
      document.documentElement.classList.toggle('dark', prefersDark)
    } else {
      document.documentElement.setAttribute('data-theme', theme)
      document.documentElement.classList.toggle('dark', theme === 'dark')
    }
  }

  function updateSetting<K extends keyof AppSettings>(key: K, value: AppSettings[K]) {
    settings.value[key] = value
    saveSettings()
    if (key === 'theme') {
      applyTheme()
    }
  }

  function updateModelProvider(providerId: string, updates: Partial<ModelProvider>) {
    const idx = settings.value.modelProviders.findIndex((p) => p.id === providerId)
    if (idx !== -1) {
      settings.value.modelProviders[idx] = {
        ...settings.value.modelProviders[idx],
        ...updates,
      }
      saveSettings()
    }
  }

  function resetToDefaults() {
    settings.value = { ...DEFAULT_SETTINGS }
    saveSettings()
    applyTheme()
  }

  // Initialize
  loadSettings()

  return {
    settings,
    isLoaded,
    loadSettings,
    saveSettings,
    applyTheme,
    updateSetting,
    updateModelProvider,
    resetToDefaults,
  }
})
