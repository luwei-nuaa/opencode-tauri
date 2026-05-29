<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useSessionStore } from '@/stores/session'
import { useWorkspaceStore } from '@/stores/workspace'

const router = useRouter()
const sessionStore = useSessionStore()
const workspace = useWorkspaceStore()

function newSession(mode: 'build' | 'plan' | 'general' = 'general') {
  const id = sessionStore.createNewSession(mode)
  router.push({ name: 'session', params: { id } })
}

function openProject() {
  workspace.openProject()
}

// Load recent projects
workspace.loadRecentProjects()
</script>

<template>
  <div class="home-view">
    <div class="home-content">
      <div class="hero">
        <div class="hero-icon">
          <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
            <path d="M12 2L2 7l10 5 10-5-10-5z" />
            <path d="M2 17l10 5 10-5" />
            <path d="M2 12l10 5 10-5" />
          </svg>
        </div>
        <h1 class="hero-title">Welcome to OpenCode</h1>
        <p class="hero-subtitle">
          Your AI-powered coding assistant. Build, plan, and analyze your code with intelligent agents.
        </p>
      </div>

      <div class="quick-actions">
        <button class="action-card" @click="newSession('build')">
          <div class="action-icon build">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M14.7 6.3a1 1 0 000 1.4l1.6 1.6a1 1 0 001.4 0l3.77-3.77a6 6 0 01-7.94 7.94l-6.91 6.91a2.12 2.12 0 01-3-3l6.91-6.91a6 6 0 017.94-7.94l-3.76 3.76z" />
            </svg>
          </div>
          <h3>Build</h3>
          <p>Autonomous agent that implements features and fixes bugs</p>
        </button>

        <button class="action-card" @click="newSession('plan')">
          <div class="action-icon plan">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M16 4h2a2 2 0 012 2v14a2 2 0 01-2 2H6a2 2 0 01-2-2V6a2 2 0 012-2h2" />
              <rect x="8" y="2" width="8" height="4" rx="1" ry="1" />
            </svg>
          </div>
          <h3>Plan</h3>
          <p>Planning agent for architecture analysis and implementation plans</p>
        </button>

        <button class="action-card" @click="newSession('general')">
          <div class="action-icon general">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
            </svg>
          </div>
          <h3>Chat</h3>
          <p>General-purpose assistant for questions and coding help</p>
        </button>
      </div>

      <!-- Open Project -->
      <div class="home-section">
        <h2>Open a Project</h2>
        <button class="open-project-btn" @click="openProject">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M22 19a2 2 0 01-2 2H4a2 2 0 01-2-2V5a2 2 0 012-2h5l2 3h9a2 2 0 012 2z" />
          </svg>
          Open Folder
        </button>

        <!-- Recent projects -->
        <div v-if="workspace.recentProjects.length" class="recent-projects">
          <h3>Recent Projects</h3>
          <div
            v-for="project in workspace.recentProjects.slice(0, 5)"
            :key="project.id"
            class="recent-project-item"
            @click="workspace.openProject(project.path)"
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M22 19a2 2 0 01-2 2H4a2 2 0 01-2-2V5a2 2 0 012-2h5l2 3h9a2 2 0 012 2z" />
            </svg>
            <div class="project-info">
              <span class="project-name">{{ project.name }}</span>
              <span class="project-path">{{ project.path }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Keyboard shortcuts -->
      <div class="home-section">
        <h2>Keyboard Shortcuts</h2>
        <div class="shortcuts-list">
          <div class="shortcut-item">
            <kbd>Ctrl+Shift+O</kbd>
            <span>Show/Hide Window</span>
          </div>
          <div class="shortcut-item">
            <kbd>Ctrl+Shift+N</kbd>
            <span>New Session</span>
          </div>
          <div class="shortcut-item">
            <kbd>Enter</kbd>
            <span>Send Message</span>
          </div>
          <div class="shortcut-item">
            <kbd>Shift+Enter</kbd>
            <span>New Line</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.home-view {
  height: 100%;
  overflow-y: auto;
  background: var(--color-bg-primary);
}

.home-content {
  max-width: 720px;
  margin: 0 auto;
  padding: 40px 24px;
}

.hero {
  text-align: center;
  margin-bottom: 40px;
}

.hero-icon {
  color: var(--color-accent);
  margin-bottom: 16px;
  opacity: 0.8;
}

.hero-title {
  font-size: 28px;
  font-weight: 700;
  color: var(--color-text-primary);
  margin-bottom: 8px;
}

.hero-subtitle {
  font-size: 14px;
  color: var(--color-text-secondary);
  line-height: 1.6;
  max-width: 480px;
  margin: 0 auto;
}

.quick-actions {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 40px;
}

.action-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 24px 16px;
  background: var(--color-bg-secondary);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: all var(--transition-normal);
}

.action-card:hover {
  border-color: var(--color-border-focus);
  background: var(--color-bg-tertiary);
  transform: translateY(-2px);
}

.action-icon {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  margin-bottom: 12px;
}

.action-icon.build {
  background: rgba(59, 130, 246, 0.1);
  color: #60a5fa;
}

.action-icon.plan {
  background: rgba(234, 179, 8, 0.1);
  color: #facc15;
}

.action-icon.general {
  background: rgba(34, 197, 94, 0.1);
  color: #4ade80;
}

.action-card h3 {
  font-size: 15px;
  font-weight: 600;
  color: var(--color-text-primary);
  margin-bottom: 4px;
}

.action-card p {
  font-size: 12px;
  color: var(--color-text-tertiary);
  line-height: 1.5;
}

.home-section {
  margin-bottom: 32px;
}

.home-section h2 {
  font-size: 16px;
  font-weight: 600;
  color: var(--color-text-primary);
  margin-bottom: 12px;
}

.open-project-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: var(--color-bg-secondary);
  color: var(--color-text-primary);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  font-size: 14px;
  cursor: pointer;
  transition: all var(--transition-fast);
  width: 100%;
  justify-content: center;
}

.open-project-btn:hover {
  background: var(--color-bg-tertiary);
  border-color: var(--color-border-focus);
}

.recent-projects {
  margin-top: 16px;
}

.recent-projects h3 {
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: var(--color-text-secondary);
  margin-bottom: 8px;
}

.recent-project-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: background var(--transition-fast);
}

.recent-project-item:hover {
  background: var(--color-bg-hover);
}

.recent-project-item svg {
  color: var(--color-text-tertiary);
  flex-shrink: 0;
}

.project-info {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.project-name {
  font-size: 13px;
  font-weight: 500;
  color: var(--color-text-primary);
}

.project-path {
  font-size: 11px;
  font-family: var(--font-mono);
  color: var(--color-text-tertiary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.shortcuts-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.shortcut-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 12px;
}

kbd {
  display: inline-flex;
  align-items: center;
  padding: 2px 8px;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 4px;
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--color-text-secondary);
  min-width: 120px;
}

.shortcut-item span {
  color: var(--color-text-tertiary);
}
</style>
