<script setup lang="ts">
import { useServer } from '@/composables/useSSE'
import { useWorkspaceStore } from '@/stores/workspace'

const emit = defineEmits<{
  toggleSidebar: []
  toggleWorkspace: []
}>()

const { status } = useServer()
const workspace = useWorkspaceStore()

const statusColor = () => {
  switch (status.value.status) {
    case 'running': return 'bg-green-500'
    case 'starting': return 'bg-yellow-500'
    case 'failed': return 'bg-red-500'
    default: return 'bg-gray-500'
  }
}

const statusText = () => {
  switch (status.value.status) {
    case 'running': return `Running :${status.value.port}`
    case 'starting': return 'Starting...'
    case 'failed': return 'Failed'
    case 'stopping': return 'Stopping...'
    default: return 'Stopped'
  }
}
</script>

<template>
  <div class="title-bar" data-tauri-drag-region>
    <div class="title-bar-left">
      <button class="title-bar-btn" @click="emit('toggleSidebar')" title="Toggle Sidebar">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="3" y="3" width="18" height="18" rx="2" />
          <line x1="9" y1="3" x2="9" y2="21" />
        </svg>
      </button>
      <div class="app-brand" data-tauri-drag-region>
        <span class="app-name">OpenCode</span>
      </div>
    </div>

    <div class="title-bar-center" data-tauri-drag-region>
      <span v-if="workspace.hasProject" class="project-name">
        {{ workspace.projectName }}
      </span>
    </div>

    <div class="title-bar-right">
      <div class="server-status" :title="statusText()">
        <span class="status-dot" :class="statusColor()" />
        <span class="status-text">{{ statusText() }}</span>
      </div>
      <button class="title-bar-btn" @click="emit('toggleWorkspace')" title="Toggle Workspace">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M22 19a2 2 0 01-2 2H4a2 2 0 01-2-2V5a2 2 0 012-2h5l2 3h9a2 2 0 012 2z" />
        </svg>
      </button>
    </div>
  </div>
</template>

<style scoped>
.title-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: var(--header-height);
  padding: 0 12px;
  background: var(--color-bg-secondary);
  border-bottom: 1px solid var(--color-border);
  user-select: none;
  -webkit-app-region: drag;
}

.title-bar-left,
.title-bar-right {
  display: flex;
  align-items: center;
  gap: 8px;
  -webkit-app-region: no-drag;
}

.title-bar-center {
  flex: 1;
  text-align: center;
  -webkit-app-region: drag;
}

.title-bar-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border: none;
  background: transparent;
  color: var(--color-text-secondary);
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.title-bar-btn:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
}

.app-brand {
  display: flex;
  align-items: center;
  gap: 6px;
}

.app-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--color-text-primary);
  letter-spacing: 0.5px;
}

.project-name {
  font-size: 12px;
  color: var(--color-text-secondary);
  font-weight: 500;
}

.server-status {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 8px;
  border-radius: var(--radius-sm);
  background: var(--color-bg-tertiary);
  font-size: 11px;
  color: var(--color-text-secondary);
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.status-text {
  font-family: var(--font-mono);
  font-size: 10px;
}
</style>
