<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import Sidebar from './Sidebar.vue'
import TitleBar from './TitleBar.vue'
import StatusBar from './StatusBar.vue'
import { useWorkspaceStore } from '@/stores/workspace'

const router = useRouter()
const workspace = useWorkspaceStore()
const sidebarCollapsed = ref(false)
const workspacePanelVisible = ref(true)

const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

const toggleWorkspace = () => {
  workspacePanelVisible.value = !workspacePanelVisible.value
}

// Handle file drop
const handleDrop = async (e: DragEvent) => {
  e.preventDefault()
  const files = e.dataTransfer?.files
  if (files && files.length > 0) {
    // In Tauri, we handle directory drops via the fileDropEnabled config
    const path = (files[0] as any).path
    if (path) {
      await workspace.openProject(path)
    }
  }
}

const handleDragOver = (e: DragEvent) => {
  e.preventDefault()
}
</script>

<template>
  <div
    class="app-layout"
    @drop="handleDrop"
    @dragover="handleDragOver"
  >
    <TitleBar
      @toggle-sidebar="toggleSidebar"
      @toggle-workspace="toggleWorkspace"
    />

    <div class="app-body">
      <Transition name="slide">
        <Sidebar
          v-if="!sidebarCollapsed"
          class="app-sidebar"
          @collapse="toggleSidebar"
        />
      </Transition>

      <main class="app-main">
        <router-view />
      </main>

      <Transition name="slide-right">
        <div
          v-if="workspacePanelVisible && workspace.hasProject"
          class="workspace-panel"
        >
          <WorkspacePanel />
        </div>
      </Transition>
    </div>

    <StatusBar />
  </div>
</template>

<script lang="ts">
import WorkspacePanel from '../workspace/WorkspacePanel.vue'

export default {
  components: { WorkspacePanel },
}
</script>

<style scoped>
.app-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  width: 100vw;
  overflow: hidden;
  background: var(--color-bg-primary);
}

.app-body {
  display: flex;
  flex: 1;
  overflow: hidden;
}

.app-sidebar {
  width: var(--sidebar-width);
  min-width: var(--sidebar-width);
  border-right: 1px solid var(--color-border);
  background: var(--color-bg-secondary);
  overflow: hidden;
}

.app-main {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.workspace-panel {
  width: var(--panel-width);
  min-width: var(--panel-width);
  border-left: 1px solid var(--color-border);
  background: var(--color-bg-secondary);
  overflow: hidden;
}

/* Transitions */
.slide-enter-active,
.slide-leave-active {
  transition: all var(--transition-normal);
}

.slide-enter-from,
.slide-leave-to {
  transform: translateX(-100%);
  opacity: 0;
}

.slide-right-enter-active,
.slide-right-leave-active {
  transition: all var(--transition-normal);
}

.slide-right-enter-from,
.slide-right-leave-to {
  transform: translateX(100%);
  opacity: 0;
}
</style>
