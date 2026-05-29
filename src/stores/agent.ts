import { defineStore } from 'pinia'
import { ref } from 'vue'
import { invoke } from '@tauri-apps/api/core'

export interface AgentMode {
  id: 'build' | 'plan' | 'general'
  name: string
  description: string
  icon: string
}

export const AGENT_MODES: AgentMode[] = [
  {
    id: 'build',
    name: 'Build',
    description: 'Autonomous coding agent that implements features, fixes bugs, and makes changes to your codebase',
    icon: 'Hammer',
  },
  {
    id: 'plan',
    name: 'Plan',
    description: 'Planning agent that analyzes code, creates implementation plans, and reviews architecture',
    icon: 'ClipboardList',
  },
  {
    id: 'general',
    name: 'General',
    description: 'General-purpose agent for questions, explanations, and broader coding assistance',
    icon: 'MessageSquare',
  },
]

export interface ToolPermission {
  tool: string
  permission: 'allow' | 'ask' | 'deny'
}

export const DEFAULT_TOOL_PERMISSIONS: ToolPermission[] = [
  { tool: 'read_file', permission: 'allow' },
  { tool: 'write_file', permission: 'ask' },
  { tool: 'edit_file', permission: 'ask' },
  { tool: 'bash', permission: 'ask' },
  { tool: 'grep', permission: 'allow' },
  { tool: 'glob', permission: 'allow' },
  { tool: 'list_files', permission: 'allow' },
  { tool: 'delete_file', permission: 'deny' },
]

export const useAgentStore = defineStore('agent', () => {
  const isProcessing = ref(false)
  const currentMode = ref<'build' | 'plan' | 'general'>('general')
  const pendingConfirmations = ref<
    Array<{
      id: string
      toolCallId: string
      toolName: string
      input: Record<string, any>
      resolve: (approved: boolean) => void
    }>
  >([])

  function addConfirmation(
    toolCallId: string,
    toolName: string,
    input: Record<string, any>
  ): Promise<boolean> {
    return new Promise((resolve) => {
      pendingConfirmations.value.push({
        id: crypto.randomUUID(),
        toolCallId,
        toolName,
        input,
        resolve,
      })
    })
  }

  function resolveConfirmation(id: string, approved: boolean) {
    const idx = pendingConfirmations.value.findIndex((c) => c.id === id)
    if (idx !== -1) {
      pendingConfirmations.value[idx].resolve(approved)
      pendingConfirmations.value.splice(idx, 1)
    }
  }

  function resolveAllConfirmations(approved: boolean) {
    pendingConfirmations.value.forEach((c) => c.resolve(approved))
    pendingConfirmations.value = []
  }

  return {
    isProcessing,
    currentMode,
    pendingConfirmations,
    addConfirmation,
    resolveConfirmation,
    resolveAllConfirmations,
  }
})
