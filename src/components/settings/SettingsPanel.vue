<script setup lang="ts">
import { computed } from 'vue'
import { useSettingsStore, type ModelProvider } from '@/stores/settings'

const settings = useSettingsStore()

const themeOptions = [
  { value: 'dark', label: 'Dark' },
  { value: 'light', label: 'Light' },
  { value: 'system', label: 'System' },
]

const agentModeOptions = [
  { value: 'build', label: 'Build' },
  { value: 'plan', label: 'Plan' },
  { value: 'general', label: 'General' },
]

const activeProvider = computed(() =>
  settings.settings.modelProviders.find((p) =>
    p.models.some((m) => m.id === settings.settings.activeModel)
  )
)

function setActiveModel(modelId: string) {
  settings.updateSetting('activeModel', modelId)
}

function updateProviderApiKey(providerId: string, apiKey: string) {
  settings.updateModelProvider(providerId, { apiKey })
}
</script>

<template>
  <div class="settings-panel">
    <h2 class="settings-title">Settings</h2>

    <!-- Appearance -->
    <section class="settings-section">
      <h3 class="section-title">Appearance</h3>
      <div class="setting-row">
        <label class="setting-label">Theme</label>
        <div class="setting-control">
          <select
            :value="settings.settings.theme"
            class="setting-select"
            @change="settings.updateSetting('theme', ($event.target as HTMLSelectElement).value as any)"
          >
            <option v-for="opt in themeOptions" :key="opt.value" :value="opt.value">
              {{ opt.label }}
            </option>
          </select>
        </div>
      </div>
      <div class="setting-row">
        <label class="setting-label">Font Size</label>
        <div class="setting-control">
          <input
            type="range"
            :value="settings.settings.fontSize"
            min="12"
            max="20"
            step="1"
            class="setting-range"
            @input="settings.updateSetting('fontSize', Number(($event.target as HTMLInputElement).value))"
          />
          <span class="range-value">{{ settings.settings.fontSize }}px</span>
        </div>
      </div>
      <div class="setting-row">
        <label class="setting-label">Editor Font</label>
        <div class="setting-control">
          <select
            :value="settings.settings.editorFont"
            class="setting-select"
            @change="settings.updateSetting('editorFont', ($event.target as HTMLSelectElement).value)"
          >
            <option value="JetBrains Mono">JetBrains Mono</option>
            <option value="Fira Code">Fira Code</option>
            <option value="Source Code Pro">Source Code Pro</option>
            <option value="Cascadia Code">Cascadia Code</option>
          </select>
        </div>
      </div>
    </section>

    <!-- Model Provider -->
    <section class="settings-section">
      <h3 class="section-title">Model Providers</h3>
      <div class="setting-row">
        <label class="setting-label">Active Model</label>
        <div class="setting-control">
          <select
            :value="settings.settings.activeModel"
            class="setting-select"
            @change="setActiveModel(($event.target as HTMLSelectElement).value)"
          >
            <optgroup
              v-for="provider in settings.settings.modelProviders"
              :key="provider.id"
              :label="provider.name"
            >
              <option v-for="model in provider.models" :key="model.id" :value="model.id">
                {{ model.name }}
              </option>
            </optgroup>
          </select>
        </div>
      </div>

      <div v-for="provider in settings.settings.modelProviders" :key="provider.id" class="provider-card">
        <h4 class="provider-name">{{ provider.name }}</h4>
        <div class="provider-field">
          <label>API Key</label>
          <input
            type="password"
            :value="provider.apiKey"
            class="setting-input"
            :placeholder="`Enter ${provider.name} API key`"
            @input="updateProviderApiKey(provider.id, ($event.target as HTMLInputElement).value)"
          />
        </div>
        <div v-if="provider.baseUrl" class="provider-field">
          <label>Base URL</label>
          <input
            type="text"
            :value="provider.baseUrl"
            class="setting-input"
            readonly
          />
        </div>
      </div>
    </section>

    <!-- Agent Behavior -->
    <section class="settings-section">
      <h3 class="section-title">Agent Behavior</h3>
      <div class="setting-row">
        <label class="setting-label">Default Mode</label>
        <div class="setting-control">
          <select
            :value="settings.settings.defaultAgentMode"
            class="setting-select"
            @change="settings.updateSetting('defaultAgentMode', ($event.target as HTMLSelectElement).value as any)"
          >
            <option v-for="opt in agentModeOptions" :key="opt.value" :value="opt.value">
              {{ opt.label }}
            </option>
          </select>
        </div>
      </div>

      <div class="permission-grid">
        <h4 class="permission-title">Tool Permissions</h4>
        <div
          v-for="(permission, tool) in settings.settings.toolPermissions"
          :key="tool"
          class="permission-row"
        >
          <span class="permission-tool">{{ tool }}</span>
          <div class="permission-buttons">
            <button
              v-for="level in (['allow', 'ask', 'deny'] as const)"
              :key="level"
              class="permission-btn"
              :class="{ active: permission === level, [level]: permission === level }"
              @click="settings.settings.toolPermissions[tool] = level; settings.saveSettings()"
            >
              {{ level }}
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- Server -->
    <section class="settings-section">
      <h3 class="section-title">Server</h3>
      <div class="setting-row">
        <label class="setting-label">Auto Start Server</label>
        <div class="setting-control">
          <label class="toggle">
            <input
              type="checkbox"
              :checked="settings.settings.autoStartServer"
              @change="settings.updateSetting('autoStartServer', ($event.target as HTMLInputElement).checked)"
            />
            <span class="toggle-slider" />
          </label>
        </div>
      </div>
      <div class="setting-row">
        <label class="setting-label">Default Port</label>
        <div class="setting-control">
          <input
            type="number"
            :value="settings.settings.defaultPort"
            class="setting-input small"
            min="1024"
            max="65535"
            @change="settings.updateSetting('defaultPort', Number(($event.target as HTMLInputElement).value))"
          />
        </div>
      </div>
    </section>

    <!-- Chat -->
    <section class="settings-section">
      <h3 class="section-title">Chat</h3>
      <div class="setting-row">
        <label class="setting-label">Send with Enter</label>
        <div class="setting-control">
          <label class="toggle">
            <input
              type="checkbox"
              :checked="settings.settings.sendWithEnter"
              @change="settings.updateSetting('sendWithEnter', ($event.target as HTMLInputElement).checked)"
            />
            <span class="toggle-slider" />
          </label>
        </div>
      </div>
      <div class="setting-row">
        <label class="setting-label">Show Line Numbers</label>
        <div class="setting-control">
          <label class="toggle">
            <input
              type="checkbox"
              :checked="settings.settings.showLineNumbers"
              @change="settings.updateSetting('showLineNumbers', ($event.target as HTMLInputElement).checked)"
            />
            <span class="toggle-slider" />
          </label>
        </div>
      </div>
    </section>

    <!-- Reset -->
    <div class="settings-footer">
      <button class="reset-btn" @click="settings.resetToDefaults()">
        Reset to Defaults
      </button>
    </div>
  </div>
</template>

<style scoped>
.settings-panel {
  padding: 24px;
  max-width: 640px;
  margin: 0 auto;
  overflow-y: auto;
  height: 100%;
}

.settings-title {
  font-size: 20px;
  font-weight: 700;
  margin-bottom: 24px;
  color: var(--color-text-primary);
}

.settings-section {
  margin-bottom: 28px;
}

.section-title {
  font-size: 14px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: var(--color-text-secondary);
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--color-border);
}

.setting-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 0;
}

.setting-label {
  font-size: 13px;
  color: var(--color-text-primary);
}

.setting-control {
  display: flex;
  align-items: center;
  gap: 8px;
}

.setting-select {
  padding: 6px 10px;
  background: var(--color-bg-tertiary);
  color: var(--color-text-primary);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  font-size: 12px;
  outline: none;
}

.setting-select:focus {
  border-color: var(--color-accent);
}

.setting-input {
  padding: 6px 10px;
  background: var(--color-bg-tertiary);
  color: var(--color-text-primary);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  font-size: 12px;
  outline: none;
  width: 240px;
}

.setting-input.small {
  width: 100px;
}

.setting-input:focus {
  border-color: var(--color-accent);
}

.setting-range {
  width: 120px;
}

.range-value {
  font-size: 11px;
  font-family: var(--font-mono);
  color: var(--color-text-tertiary);
  min-width: 36px;
}

.toggle {
  position: relative;
  display: inline-block;
  width: 36px;
  height: 20px;
}

.toggle input {
  opacity: 0;
  width: 0;
  height: 0;
}

.toggle-slider {
  position: absolute;
  cursor: pointer;
  inset: 0;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: 10px;
  transition: all var(--transition-fast);
}

.toggle-slider::before {
  content: '';
  position: absolute;
  height: 14px;
  width: 14px;
  left: 2px;
  bottom: 2px;
  background: var(--color-text-secondary);
  border-radius: 50%;
  transition: all var(--transition-fast);
}

.toggle input:checked + .toggle-slider {
  background: var(--color-accent);
  border-color: var(--color-accent);
}

.toggle input:checked + .toggle-slider::before {
  transform: translateX(16px);
  background: white;
}

.provider-card {
  padding: 12px;
  background: var(--color-bg-tertiary);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  margin-top: 8px;
}

.provider-name {
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 8px;
  color: var(--color-text-primary);
}

.provider-field {
  margin-top: 6px;
}

.provider-field label {
  font-size: 11px;
  color: var(--color-text-tertiary);
  display: block;
  margin-bottom: 4px;
}

.provider-field .setting-input {
  width: 100%;
}

.permission-grid {
  margin-top: 8px;
}

.permission-title {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-text-secondary);
  margin-bottom: 8px;
}

.permission-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 4px 0;
}

.permission-tool {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--color-text-primary);
}

.permission-buttons {
  display: flex;
  gap: 4px;
}

.permission-btn {
  padding: 3px 10px;
  border: 1px solid var(--color-border);
  background: transparent;
  color: var(--color-text-tertiary);
  border-radius: 3px;
  font-size: 10px;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.permission-btn.active.allow {
  background: rgba(34, 197, 94, 0.15);
  color: #4ade80;
  border-color: rgba(34, 197, 94, 0.3);
}

.permission-btn.active.ask {
  background: rgba(234, 179, 8, 0.15);
  color: #facc15;
  border-color: rgba(234, 179, 8, 0.3);
}

.permission-btn.active.deny {
  background: rgba(239, 68, 68, 0.15);
  color: #f87171;
  border-color: rgba(239, 68, 68, 0.3);
}

.settings-footer {
  padding-top: 20px;
  border-top: 1px solid var(--color-border);
}

.reset-btn {
  padding: 8px 16px;
  background: var(--color-bg-tertiary);
  color: var(--color-text-secondary);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  font-size: 12px;
  cursor: pointer;
}

.reset-btn:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
}
</style>
