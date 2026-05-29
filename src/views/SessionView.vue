<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useSessionStore } from '@/stores/session'
import { useAgentStore } from '@/stores/agent'
import ChatInterface from '@/components/agent/ChatInterface.vue'

const route = useRoute()
const sessionStore = useSessionStore()
const agentStore = useAgentStore()

const sessionId = computed(() => route.params.id as string)

onMounted(() => {
  if (sessionId.value && sessionStore.currentSessionId !== sessionId.value) {
    sessionStore.currentSessionId = sessionId.value
    // If session doesn't exist, create it
    if (!sessionStore.sessions.find((s) => s.id === sessionId.value)) {
      sessionStore.createNewSession('general')
    }
  }
})

const currentSession = computed(() =>
  sessionStore.sessions.find((s) => s.id === sessionId.value)
)
</script>

<template>
  <div class="session-view">
    <div v-if="currentSession" class="session-container">
      <!-- Session header -->
      <div class="session-header">
        <div class="session-header-left">
          <span class="session-mode" :class="currentSession.agentMode">
            {{ currentSession.agentMode }}
          </span>
          <h2 class="session-title">{{ currentSession.title }}</h2>
        </div>
        <div class="session-header-right">
          <button class="header-btn" @click="sessionStore.shareSession(currentSession.id)" title="Share Session">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="18" cy="5" r="3" /><circle cx="6" cy="12" r="3" /><circle cx="18" cy="19" r="3" />
              <line x1="8.59" y1="13.51" x2="15.42" y2="17.49" />
              <line x1="15.41" y1="6.51" x2="8.59" y2="10.49" />
            </svg>
            Share
          </button>
          <button class="header-btn" @click="sessionStore.exportSession(currentSession.id)" title="Export Session">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
              <polyline points="7 10 12 15 17 10" />
              <line x1="12" y1="15" x2="12" y2="3" />
            </svg>
            Export
          </button>
        </div>
      </div>

      <!-- Chat interface -->
      <ChatInterface />
    </div>

    <div v-else class="no-session">
      <p>Session not found</p>
    </div>
  </div>
</template>

<style scoped>
.session-view {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--color-bg-primary);
}

.session-container {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.session-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px;
  border-bottom: 1px solid var(--color-border);
  background: var(--color-bg-secondary);
}

.session-header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.session-mode {
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  padding: 2px 8px;
  border-radius: 3px;
}

.session-mode.build { background: rgba(59, 130, 246, 0.15); color: #60a5fa; }
.session-mode.plan { background: rgba(234, 179, 8, 0.15); color: #facc15; }
.session-mode.general { background: rgba(34, 197, 94, 0.15); color: #4ade80; }

.session-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--color-text-primary);
}

.session-header-right {
  display: flex;
  gap: 6px;
}

.header-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 5px 10px;
  background: transparent;
  color: var(--color-text-secondary);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  font-size: 11px;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.header-btn:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
  border-color: var(--color-border-focus);
}

.no-session {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--color-text-tertiary);
}
</style>
