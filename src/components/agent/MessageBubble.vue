<script setup lang="ts">
import { computed, ref } from 'vue'
import type { Message } from '@/stores/session'
import { marked } from 'marked'
import hljs from 'highlight.js'

const props = defineProps<{
  message: Message
}>()

const isCopied = ref(false)

// Configure marked
marked.setOptions({
  highlight(code: string, lang: string) {
    if (lang && hljs.getLanguage(lang)) {
      return hljs.highlight(code, { language: lang }).value
    }
    return hljs.highlightAuto(code).value
  },
  breaks: true,
  gfm: true,
})

const renderedContent = computed(() => {
  if (!props.message.content) return ''
  return marked.parse(props.message.content)
})

function copyContent() {
  navigator.clipboard.writeText(props.message.content)
  isCopied.value = true
  setTimeout(() => { isCopied.value = false }, 2000)
}

function formatTime(timestamp: string) {
  return new Date(timestamp).toLocaleTimeString([], {
    hour: '2-digit',
    minute: '2-digit',
  })
}
</script>

<template>
  <div class="message-bubble" :class="message.role">
    <div class="message-header">
      <div class="message-avatar">
        <template v-if="message.role === 'user'">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2" />
            <circle cx="12" cy="7" r="4" />
          </svg>
        </template>
        <template v-else>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2L2 7l10 5 10-5-10-5z" />
            <path d="M2 17l10 5 10-5" />
            <path d="M2 12l10 5 10-5" />
          </svg>
        </template>
      </div>
      <span class="message-sender">
        {{ message.role === 'user' ? 'You' : 'OpenCode' }}
      </span>
      <span class="message-time">{{ formatTime(message.timestamp) }}</span>
      <button v-if="message.role === 'assistant' && !message.isStreaming" class="copy-btn" @click="copyContent">
        <svg v-if="!isCopied" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="9" y="9" width="13" height="13" rx="2" ry="2" />
          <path d="M5 15H4a2 2 0 01-2-2V4a2 2 0 012-2h9a2 2 0 012 2v1" />
        </svg>
        <svg v-else width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polyline points="20 6 9 17 4 12" />
        </svg>
      </button>
    </div>
    <div class="message-content markdown-content" v-html="renderedContent" />
  </div>
</template>

<style scoped>
.message-bubble {
  padding: 12px 16px;
  border-radius: var(--radius-lg);
  position: relative;
}

.message-bubble.user {
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.2);
}

.message-bubble.assistant {
  background: var(--color-bg-secondary);
  border: 1px solid var(--color-border);
}

.message-bubble.system {
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  font-style: italic;
  color: var(--color-text-secondary);
}

.message-header {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
}

.message-avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: var(--color-bg-tertiary);
  color: var(--color-text-secondary);
}

.message-bubble.user .message-avatar {
  background: rgba(59, 130, 246, 0.2);
  color: #60a5fa;
}

.message-bubble.assistant .message-avatar {
  background: rgba(34, 197, 94, 0.2);
  color: #4ade80;
}

.message-sender {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-text-primary);
}

.message-time {
  font-size: 10px;
  color: var(--color-text-tertiary);
  margin-left: auto;
  font-family: var(--font-mono);
}

.copy-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  border: none;
  background: transparent;
  color: var(--color-text-tertiary);
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
  opacity: 0;
}

.message-bubble:hover .copy-btn {
  opacity: 1;
}

.copy-btn:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
}

.message-content {
  font-size: 14px;
  line-height: 1.7;
  color: var(--color-text-primary);
  word-break: break-word;
}

.message-content :deep(pre) {
  position: relative;
  margin: 8px 0;
  padding: 14px;
  border-radius: var(--radius-md);
  background: var(--color-bg-primary) !important;
  border: 1px solid var(--color-border);
  overflow-x: auto;
}

.message-content :deep(code) {
  font-family: var(--font-mono);
  font-size: 13px;
}

.message-content :deep(pre code) {
  background: none !important;
  padding: 0;
}
</style>
