<script setup lang="ts">
import { ref, computed } from 'vue'
import { useWorkspaceStore, type FileNode } from '@/stores/workspace'

const workspace = useWorkspaceStore()
const editingFile = ref<string | null>(null)
const editorContent = ref('')

function toggleNode(node: FileNode) {
  workspace.toggleNode(node.path)
  if (node.isDir) {
    // Lazy-load children if not loaded
    if (!node.children) {
      // Would invoke Tauri command to load children
    }
  } else {
    openFile(node)
  }
}

async function openFile(node: FileNode) {
  await workspace.openFile(node.path)
  editingFile.value = node.path
  editorContent.value = workspace.fileContent || ''
}

function getNodeIcon(node: FileNode): string {
  if (node.isDir) return '📁'
  const ext = node.name.split('.').pop()?.toLowerCase()
  switch (ext) {
    case 'ts': case 'tsx': return '🟦'
    case 'js': case 'jsx': return '🟨'
    case 'vue': return '🟢'
    case 'rs': return '🟧'
    case 'py': return '🐍'
    case 'md': return '📝'
    case 'json': return '📋'
    case 'css': case 'scss': return '🎨'
    case 'html': return '🌐'
    case 'toml': case 'yaml': case 'yml': return '⚙️'
    default: return '📄'
  }
}
</script>

<template>
  <div class="workspace-panel">
    <div class="panel-header">
      <h3 class="panel-title">Files</h3>
      <button class="btn-icon" @click="workspace.openProject()" title="Open Project">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M22 19a2 2 0 01-2 2H4a2 2 0 01-2-2V5a2 2 0 012-2h5l2 3h9a2 2 0 012 2z" />
        </svg>
      </button>
    </div>

    <div v-if="!workspace.hasProject" class="no-project">
      <p>No project open</p>
      <button class="open-btn" @click="workspace.openProject()">
        Open Folder
      </button>
      <p class="hint">Or drag a folder to the window</p>
    </div>

    <div v-else class="file-tree">
      <template v-if="workspace.fileTree">
        <FileTreeNode
          :node="workspace.fileTree"
          :depth="0"
          :expanded-paths="workspace.expandedPaths"
          :selected-file="workspace.selectedFile"
          @toggle="toggleNode"
        />
      </template>
    </div>

    <!-- File editor area -->
    <div v-if="editingFile" class="editor-area">
      <div class="editor-header">
        <span class="editor-filename">{{ editingFile.split('/').pop() }}</span>
        <button class="btn-icon" @click="editingFile = null">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
          </svg>
        </button>
      </div>
      <textarea
        v-model="editorContent"
        class="editor-textarea code-block"
        spellcheck="false"
      />
    </div>
  </div>
</template>

<script lang="ts">
import FileTreeNode from './FileTreeNode.vue'

export default {
  components: { FileTreeNode },
}
</script>

<style scoped>
.workspace-panel {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 12px;
  border-bottom: 1px solid var(--color-border);
}

.panel-title {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: var(--color-text-secondary);
}

.btn-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border: none;
  background: transparent;
  color: var(--color-text-secondary);
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.btn-icon:hover {
  background: var(--color-bg-hover);
  color: var(--color-text-primary);
}

.no-project {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex: 1;
  padding: 20px;
  text-align: center;
}

.no-project p {
  font-size: 12px;
  color: var(--color-text-tertiary);
  margin-bottom: 8px;
}

.open-btn {
  padding: 6px 16px;
  background: var(--color-accent);
  color: white;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 12px;
  cursor: pointer;
}

.open-btn:hover {
  background: var(--color-accent-hover);
}

.hint {
  font-size: 10px !important;
  margin-top: 4px;
}

.file-tree {
  flex: 1;
  overflow-y: auto;
  padding: 4px 0;
}

.editor-area {
  border-top: 1px solid var(--color-border);
  flex: 1;
  display: flex;
  flex-direction: column;
  max-height: 50%;
}

.editor-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 12px;
  background: var(--color-bg-tertiary);
  border-bottom: 1px solid var(--color-border);
}

.editor-filename {
  font-size: 11px;
  font-family: var(--font-mono);
  color: var(--color-text-secondary);
}

.editor-textarea {
  flex: 1;
  padding: 10px;
  background: var(--color-bg-primary);
  color: var(--color-text-primary);
  border: none;
  outline: none;
  resize: none;
  font-size: 12px;
  line-height: 1.6;
}
</style>
