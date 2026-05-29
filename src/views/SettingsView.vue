<script setup lang="ts">
import SettingsPanel from '@/components/settings/SettingsPanel.vue'
</script>

<template>
  <div class="settings-view">
    <SettingsPanel />
  </div>
</template>

<style scoped>
.settings-view {
  height: 100%;
  overflow-y: auto;
  background: var(--color-bg-primary);
}
</style>
