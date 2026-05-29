<script setup lang="ts">
import { ref, computed } from 'vue'
import type { ToolCall } from '@/stores/session'

const props = defineProps<{
  toolCall: ToolCall
}>()

const isExpanded = ref(false)

const statusIcon = computed(() => {
  switch (props.toolCall.status) {
    case 'pending': return '⏳'
    case 'running': return '🔄'
    case 'completed': return '✓'
    case 'failed': return '✗'
    default: return '?'
  }
})

const statusClass = computed(() => props.toolCall.status)

const inputPreview = computed(() => {
  const input = props.toolCall.input
  if (props.toolCall.name === 'bash') {
    return input.command || JSON.stringify(input)
  }
  if (props.toolCall.name === 'read_file' || props.toolCall.name === 'write_file') {
    return input.path || JSON.stringify(input)
  }
  return JSON.stringify(input, null, 2).slice(0, 100)
})
</script>

<template>
  <div class="tool-call-panel" :class="statusClass">
    <div class="tool-call-header" @click="isExpanded = !isExpanded">
      <span class="tool-status">{{ statusIcon }}</span>
      <span class="tool-name">{{ toolCall.name }}</span>
      <span class="tool-preview truncate">{{ inputPreview }}</span>
      <svg
        width="12"
        height="12"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        class="expand-icon"
        :class="{ expanded: isExpanded }"
      >
        <polyline points="6 9 12 15 18 9" />
      </svg>
    </div>
    <div v-if="isExpanded" class="tool-call-details">
      <div class="tool-section">
        <span class="tool-label">Input:</span>
        <pre class="tool-json">{{ JSON.stringify(toolCall.input, null, 2) }}</pre>
      </div>
      <div v-if="toolCall.output" class="tool-section">
        <span class="tool-label">Output:</span>
        <pre class="tool-json">{{ toolCall.output }}</pre>
      </div>
    </div>
  </div>
</template>

<style scoped>
.tool-call-panel {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  margin-top: 4px;
  overflow: hidden;
  font-size: 12px;
}

.tool-call-panel.completed {
  border-left: 2px solid var(--color-success);
}

.tool-call-panel.failed {
  border-left: 2px solid var(--color-error);
}

.tool-call-panel.running {
  border-left: 2px solid var(--color-warning);
}

.tool-call-panel.pending {
  border-left: 2px solid var(--color-text-tertiary);
}

.tool-call-header {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  cursor: pointer;
  background: var(--color-bg-tertiary);
  transition: background var(--transition-fast);
}

.tool-call-header:hover {
  background: var(--color-bg-hover);
}

.tool-status {
  font-size: 10px;
}

.tool-name {
  font-family: var(--font-mono);
  font-weight: 600;
  color: var(--color-accent);
  font-size: 11px;
}

.tool-preview {
  flex: 1;
  color: var(--color-text-tertiary);
  font-family: var(--font-mono);
  font-size: 10px;
}

.expand-icon {
  color: var(--color-text-tertiary);
  transition: transform var(--transition-fast);
}

.expand-icon.expanded {
  transform: rotate(180deg);
}

.tool-call-details {
  padding: 8px 10px;
  background: var(--color-bg-secondary);
}

.tool-section {
  margin-bottom: 6px;
}

.tool-section:last-child {
  margin-bottom: 0;
}

.tool-label {
  font-weight: 600;
  color: var(--color-text-secondary);
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.tool-json {
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--color-text-secondary);
  background: var(--color-bg-primary);
  padding: 6px 8px;
  border-radius: var(--radius-sm);
  margin-top: 4px;
  overflow-x: auto;
  max-height: 200px;
  overflow-y: auto;
}
</style>
