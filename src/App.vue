<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import AppLayout from './components/layout/AppLayout.vue'
import { useSettingsStore } from './stores/settings'
import { useSessionStore } from './stores/session'
import { listen } from '@tauri-apps/api/event'

const settings = useSettingsStore()
const sessionStore = useSessionStore()
const router = useRouter()

// Listen for Tauri shortcuts
let unlistenShortcut: (() => void) | null = null

onMounted(async () => {
  // Apply saved theme
  settings.applyTheme()

  // Listen for global shortcuts from Tauri
  unlistenShortcut = await listen('shortcut:new-session', () => {
    sessionStore.createNewSession('general')
    router.push({ name: 'session', params: { id: sessionStore.currentSessionId } })
  })

  // Listen for deep links
  await listen('deep-link://request', (event) => {
    const url = event.payload as string
    if (url.includes('session/')) {
      const sessionId = url.split('session/')[1]
      router.push({ name: 'session', params: { id: sessionId } })
    } else if (url.includes('new')) {
      sessionStore.createNewSession('general')
      router.push({ name: 'session', params: { id: sessionStore.currentSessionId } })
    }
  })
})

onUnmounted(() => {
  unlistenShortcut?.()
})
</script>

<template>
  <AppLayout />
</template>

<style>
/* Global app styles handled in main.css */
</style>
