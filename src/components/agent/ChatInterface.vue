<script setup lang="ts">
import { ref, nextTick, watch, computed } from 'vue'
import { useSessionStore } from '@/stores/session'
import MessageBubble from './MessageBubble.vue'
import ToolCallPanel from './ToolCallPanel.vue'
import CommandConfirmation from './CommandConfirmation.vue'
import { useAgentStore } from '@/stores/agent'

const sessionStore = useSessionStore()
const agentStore = useAgentStore()
const inputText = ref('')
const messagesContainer = ref<HTMLElement>()
const isSending = ref(false)

const messages = computed(() =>
  sessionStore.currentSession?.messages || []
)

const isStreaming = computed(() =>
  messages.value.some((m) => m.isStreaming)
)

watch(messages, () => {
  nextTick(() => scrollToBottom())
}, { deep: true })

function scrollToBottom() {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

async function handleSend() {
  const content = inputText.value.trim()
  if (!content || isSending.value || isStreaming.value) return

  isSending.value = true
  inputText.value = ''

  try {
    await sessionStore.sendMessage(content)
  } finally {
    isSending.value = false
    nextTick(() => scrollToBottom())
  }
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    handleSend()
  }
}
</script>

<template>
  <div class="chat-interface">
    <!-- Messages area -->
    <div ref="messagesContainer" class="messages-area">
      <div v-if="!messages.length" class="empty-chat">
        <div class="empty-icon">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
            <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
          </svg>
        </div>
        <h3>Start a conversation</h3>
        <p>Ask OpenCode to build, plan, or analyze your code</p>
      </div>

      <div
        v-for="message in messages"
        :key="message.id"
        class="message-wrapper"
        :class="message.role"
      >
        <MessageBubble :message="message" />

        <!-- Tool calls -->
        <div v-if="message.toolCalls?.length" class="tool-calls-container">
          <ToolCallPanel
            v-for="tc in message.toolCalls"
            :key="tc.id"
            :tool-call="tc"
          />
        </div>

        <!-- File operations -->
        <div v-if="message.fileOperations?.length" class="file-ops-container">
          <div
            v-for="op in message.fileOperations"
            :key="op.path"
            class="file-op-item"
          >
            <span class="file-op-type" :class="op.type">{{ op.type }}</span>
            <span class="file-op-path">{{ op.path }}</span>
          </div>
        </div>

        <!-- Command confirmations -->
        <CommandConfirmation
          v-if="message.role === 'assistant' && message.toolCalls?.some(tc => tc.status === 'pending' && tc.name === 'bash')"
          :tool-calls="message.toolCalls.filter(tc => tc.status === 'pending' && tc.name === 'bash')"
          @confirm="(id, approved) => sessionStore.confirmToolCall(sessionStore.currentSessionId, id, approved)"
        />
      </div>

      <!-- Typing indicator -->
      <div v-if="isStreaming" class="typing-indicator">
        <span></span><span></span><span></span>
      </div>
    </div>

    <!-- Input area -->
    <div class="input-area">
      <div class="input-container">
        <textarea
          v-model="inputText"
          class="chat-input"
          :placeholder="`Message OpenCode (${agentStore.currentMode} mode)...`"
          :disabled="isStreaming"
          rows="1"
          @keydown="handleKeydown"
        />
        <button
          class="send-btn"
          :disabled="!inputText.trim() || isStreaming"
          @click="handleSend"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="22" y1="2" x2="11" y2="13" />
            <polygon points="22 2 15 22 11 13 2 9 22 2" />
          </svg>
        </button>
      </div>
      <div class="input-footer">
        <span class="mode-badge" :class="agentStore.currentMode">
          {{ agentStore.currentMode }}
        </span>
        <span class="input-hint">
          Enter to send, Shift+Enter for new line
        </span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.chat-interface {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
}

.messages-area {
  flex: 1;
  overflow-y: auto;
  padding: 16px 20px;
}

.empty-chat {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--color-text-tertiary);
  text-align: center;
}

.empty-icon {
  margin-bottom: 16px;
  opacity: 0.4;
}

.empty-chat h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--color-text-secondary);
  margin-bottom: 4px;
}

.empty-chat p {
  font-size: 13px;
}

.message-wrapper {
  margin-bottom: 16px;
  max-width: 85%;
}

.message-wrapper.user {
  margin-left: auto;
}

.message-wrapper.assistant {
  margin-right: auto;
}

.tool-calls-container,
.file-ops-container {
  margin-top: 8px;
}

.file-op-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 8px;
  font-size: 11px;
  font-family: var(--font-mono);
  border-radius: var(--radius-sm);
  background: var(--color-bg-tertiary);
  margin-top: 4px;
}

.file-op-type {
  font-size: 9px;
  font-weight: 700;
  text-transform: uppercase;
  padding: 1px 4px;
  border-radius: 3px;
}

.file-op-type.read { background: rgba(59, 130, 246, 0.2); color: #60a5fa; }
.file-op-type.write { background: rgba(34, 197, 94, 0.2); color: #4ade80; }
.file-op-type.edit { background: rgba(234, 179, 8, 0.2); color: #facc15; }
.file-op-type.delete { background: rgba(239, 68, 68, 0.2); color: #f87171; }

.file-op-path {
  color: var(--color-text-secondary);
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 8px 0;
}

.typing-indicator span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--color-text-tertiary);
}

.input-area {
  border-top: 1px solid var(--color-border);
  padding: 12px 20px 8px;
  background: var(--color-bg-primary);
}

.input-container {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 8px 12px;
  transition: border-color var(--transition-fast);
}

.input-container:focus-within {
  border-color: var(--color-accent);
}

.chat-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  color: var(--color-text-primary);
  font-size: 14px;
  line-height: 1.5;
  resize: none;
  max-height: 200px;
  font-family: var(--font-sans);
}

.chat-input::placeholder {
  color: var(--color-text-tertiary);
}

.chat-input:disabled {
  opacity: 0.5;
}

.send-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border: none;
  background: var(--color-accent);
  color: white;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
  flex-shrink: 0;
}

.send-btn:hover:not(:disabled) {
  background: var(--color-accent-hover);
}

.send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.input-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 4px 0;
}

.mode-badge {
  font-size: 10px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  padding: 2px 8px;
  border-radius: 3px;
}

.mode-badge.build { background: rgba(59, 130, 246, 0.15); color: #60a5fa; }
.mode-badge.plan { background: rgba(234, 179, 8, 0.15); color: #facc15; }
.mode-badge.general { background: rgba(34, 197, 94, 0.15); color: #4ade80; }

.input-hint {
  font-size: 10px;
  color: var(--color-text-tertiary);
}
</style>
