<script setup lang="ts">
import { toRef } from "vue"
import { useSessionState } from "../composables/useSessionState"
import SessionRail from "./SessionRail.vue"
import SessionPane from "./SessionPane.vue"
import SessionReports from "./SessionReports.vue"
import "../chat-markdown.css"
import "./session-workbench.css"
import "./session-rail.css"
import "./session-pane.css"
import "./session-reports.css"
import type { AssistantCard } from "../types"

const props = defineProps<{ assistants: AssistantCard[] }>()

const {
  sessions,
  activeId,
  messages,
  currentAssistantId,
  draft,
  pending,
  liveText,
  liveThinking,
  uploading,
  loading,
  error,
  menuOpen,
  reportsOpen,
  logs,
  logsLoading,
  logsError,
  avatars,
  hasMore: moreMessages,
  loadingOlder,
  railCollapsed,
  renameId,
  renameDraft,
  currentAssistant,
  activeTitle,
  groupedLogs,
  assistantById,
  sessionTone,
  assistantName,
  statusLabel,
  statusSymbol,
  statusClass,
  isRunning,
  attachmentSrc,
  markerVars,
  openSession,
  createNew,
  deleteSession,
  startRename,
  commitRename,
  cancelRename,
  switchAssistant,
  send,
  cancel,
  pickFiles,
  removePending,
  loadOlder,
  toggleReports,
  openReport,
} = useSessionState(toRef(props, "assistants"))
</script>

<template>
  <div
    class="session-workbench"
    :class="{ 'is-reports-open': reportsOpen, 'is-rail-collapsed': railCollapsed }"
  >
    <SessionRail
      v-if="!railCollapsed"
      :sessions="sessions"
      :active-id="activeId"
      :reports-open="reportsOpen"
      :rename-id="renameId"
      :rename-draft="renameDraft"
      :assistant-by-id="assistantById"
      :assistant-name="assistantName"
      :session-tone="sessionTone"
      :status-label="statusLabel"
      :status-symbol="statusSymbol"
      :status-class="statusClass"
      :marker-vars="markerVars"
      @update:rename-draft="renameDraft = $event"
      @collapse="railCollapsed = true"
      @toggle-reports="toggleReports"
      @create="createNew"
      @open="openSession"
      @start-rename="startRename"
      @commit-rename="commitRename"
      @cancel-rename="cancelRename"
      @delete="deleteSession"
    />

    <SessionPane
      :assistants="assistants"
      :active-title="activeTitle"
      :rail-collapsed="railCollapsed"
      :messages="messages"
      :has-more="moreMessages"
      :loading-older="loadingOlder"
      :loading="loading"
      :error="error"
      :avatars="avatars"
      :live-text="liveText"
      :live-thinking="liveThinking"
      :running="isRunning()"
      :current-assistant="currentAssistant"
      :current-assistant-id="currentAssistantId"
      :draft="draft"
      :pending="pending"
      :uploading="uploading"
      :menu-open="menuOpen"
      :assistant-by-id="assistantById"
      :assistant-name="assistantName"
      :attachment-src="attachmentSrc"
      :marker-vars="markerVars"
      @expand-rail="railCollapsed = false"
      @load-older="loadOlder"
      @open-report="openReport"
      @update:draft="draft = $event"
      @pick-files="pickFiles"
      @remove-attachment="removePending"
      @send="send"
      @cancel="cancel"
      @toggle-menu="menuOpen = !menuOpen"
      @switch-assistant="switchAssistant"
    />

    <SessionReports
      v-if="reportsOpen"
      :logs="logs"
      :loading="logsLoading"
      :error="logsError"
      :grouped-logs="groupedLogs"
      :assistant-by-id="assistantById"
      :assistant-name="assistantName"
      :marker-vars="markerVars"
      @close="reportsOpen = false"
      @open="openReport"
    />
  </div>
</template>
