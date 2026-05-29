<script setup lang="ts">
import { useServer } from '@/composables/useSSE'
import { useWorkspaceStore } from '@/stores/workspace'

const { status } = useServer()
const workspace = useWorkspaceStore()
</script>

<template>
  <div class="status-bar">
    <div class="status-left">
      <span v-if="workspace.hasProject" class="status-item">
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M22 19a2 2 0 01-2 2H4a2 2 0 01-2-2V5a2 2 0 012-2h5l2 3h9a2 2 0 012 2z" />
        </svg>
        {{ workspace.projectName }}
      </span>
    </div>
    <div class="status-right">
      <span class="status-item server" :class="status.status">
        Server: {{ status.status }}
      </span>
    </div>
  </div>
</template>

<style scoped>
.status-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 24px;
  padding: 0 12px;
  background: var(--color-bg-secondary);
  border-top: 1px solid var(--color-border);
  font-size: 11px;
  color: var(--color-text-tertiary);
  user-select: none;
}

.status-left,
.status-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.status-item.server.running {
  color: var(--color-success);
}

.status-item.server.failed {
  color: var(--color-error);
}

.status-item.server.starting {
  color: var(--color-warning);
}
</style>
