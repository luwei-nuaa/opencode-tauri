<script setup lang="ts">
import type { FileNode } from '@/stores/workspace'

const props = defineProps<{
  node: FileNode
  depth: number
  expandedPaths: Set<string>
  selectedFile: string | null
}>()

const emit = defineEmits<{
  toggle: [node: FileNode]
}>()

const isExpanded = () => props.expandedPaths.has(props.node.path)
const isSelected = () => props.selectedFile === props.node.path
</script>

<template>
  <div class="file-tree-node">
    <div
      class="node-row"
      :class="{ selected: isSelected(), 'is-dir': node.isDir }"
      :style="{ paddingLeft: `${depth * 16 + 8}px` }"
      @click="emit('toggle', node)"
    >
      <span v-if="node.isDir" class="expand-arrow" :class="{ expanded: isExpanded() }">
        <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polyline points="9 18 15 12 9 6" />
        </svg>
      </span>
      <span class="node-icon">{{ node.isDir ? (isExpanded() ? '📂' : '📁') : '📄' }}</span>
      <span class="node-name">{{ node.name }}</span>
    </div>

    <div v-if="node.isDir && isExpanded() && node.children" class="node-children">
      <FileTreeNode
        v-for="child in node.children"
        :key="child.path"
        :node="child"
        :depth="depth + 1"
        :expanded-paths="expandedPaths"
        :selected-file="selectedFile"
        @toggle="emit('toggle', $event)"
      />
    </div>
  </div>
</template>

<style scoped>
.node-row {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 3px 8px;
  cursor: pointer;
  font-size: 12px;
  color: var(--color-text-secondary);
  border-radius: 2px;
  transition: background var(--transition-fast);
}

.node-row:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
}

.node-row.selected {
  background: rgba(59, 130, 246, 0.1);
  color: var(--color-accent);
}

.expand-arrow {
  display: flex;
  align-items: center;
  color: var(--color-text-tertiary);
  transition: transform var(--transition-fast);
}

.expand-arrow.expanded {
  transform: rotate(90deg);
}

.node-icon {
  font-size: 12px;
  flex-shrink: 0;
}

.node-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
