<script setup lang="ts">
import type { ToolCall } from '@/stores/session'

const props = defineProps<{
  toolCalls: ToolCall[]
}>()

const emit = defineEmits<{
  confirm: [toolCallId: string, approved: boolean]
}>()

function approveAll() {
  props.toolCalls.forEach((tc) => emit('confirm', tc.id, true))
}

function denyAll() {
  props.toolCalls.forEach((tc) => emit('confirm', tc.id, false))
}
</script>

<template>
  <div class="command-confirmation">
    <div class="confirmation-header">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z" />
        <line x1="12" y1="9" x2="12" y2="13" />
        <line x1="12" y1="17" x2="12.01" y2="17" />
      </svg>
      <span>Agent wants to execute commands</span>
    </div>
    <div class="confirmation-commands">
      <div v-for="tc in toolCalls" :key="tc.id" class="command-item">
        <code>{{ tc.input.command || JSON.stringify(tc.input) }}</code>
      </div>
    </div>
    <div class="confirmation-actions">
      <button class="btn-approve" @click="approveAll">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polyline points="20 6 9 17 4 12" />
        </svg>
        Approve
      </button>
      <button class="btn-deny" @click="denyAll">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
        </svg>
        Deny
      </button>
    </div>
  </div>
</template>

<style scoped>
.command-confirmation {
  border: 1px solid rgba(234, 179, 8, 0.3);
  background: rgba(234, 179, 8, 0.05);
  border-radius: var(--radius-md);
  padding: 12px;
  margin-top: 8px;
}

.confirmation-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  color: var(--color-warning);
  font-size: 13px;
  font-weight: 500;
}

.confirmation-commands {
  margin-bottom: 10px;
}

.command-item {
  padding: 6px 10px;
  background: var(--color-bg-primary);
  border-radius: var(--radius-sm);
  margin-top: 4px;
}

.command-item code {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--color-text-primary);
}

.confirmation-actions {
  display: flex;
  gap: 8px;
}

.btn-approve,
.btn-deny {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 14px;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.btn-approve {
  background: rgba(34, 197, 94, 0.15);
  color: #4ade80;
}

.btn-approve:hover {
  background: rgba(34, 197, 94, 0.25);
}

.btn-deny {
  background: rgba(239, 68, 68, 0.15);
  color: #f87171;
}

.btn-deny:hover {
  background: rgba(239, 68, 68, 0.25);
}
</style>
