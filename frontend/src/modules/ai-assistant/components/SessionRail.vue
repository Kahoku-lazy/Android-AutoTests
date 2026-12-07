<script setup lang="ts">
import { nextTick, ref, watch } from "vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import type { AssistantCard, AssistantThread } from "../types"

const props = defineProps<{
  sessions: AssistantThread[]
  activeId: string
  reportsOpen: boolean
  renameId: string
  renameDraft: string
  assistantById: (id: string) => AssistantCard | null
  assistantName: (id: string) => string
  sessionTone: (index: number) => string
  statusLabel: (value: string) => string
  statusSymbol: (value: string) => string
  statusClass: (value: string) => string
  markerVars: (marker: string) => Record<string, string>
  search: string
  hasMoreSessions: boolean
  loadingSessions: boolean
}>()

const emit = defineEmits<{
  "update:renameDraft": [value: string]
  "update:search": [value: string]
  "search": []
  "loadMore": []
  "collapse": []
  "toggleReports": []
  "create": []
  "open": [id: string]
  "startRename": [session: AssistantThread]
  "commitRename": []
  "cancelRename": []
  "delete": [session: AssistantThread]
}>()

const renameField = ref<HTMLInputElement | null>(null)

watch(
  () => props.renameId,
  (id) => {
    if (!id) return
    void nextTick(() => {
      const field = renameField.value
      if (field && typeof field.focus === "function") field.focus()
    })
  },
)

function displayTitle(session: AssistantThread, index: number): string {
  return session.title || `对话 ${index + 1}`
}

function onSearch(event: Event): void {
  emit("update:search", (event.target as HTMLInputElement).value)
  emit("search")
}
</script>

<template>
  <aside class="session-rail">
    <div class="session-rail__head">
      <h2>对话窗口</h2>
      <div class="session-rail__tools">
        <span>{{ sessions.length }} 个</span>
        <AppTooltip content="收起会话栏">
          <button type="button" class="rail-icon" aria-label="收起会话栏" @click="emit('collapse')">
            ‹
          </button>
        </AppTooltip>
      </div>
    </div>

    <input
      :value="search"
      class="session-search"
      type="search"
      placeholder="搜索对话或助手"
      aria-label="搜索对话或助手"
      @input="onSearch"
    />

    <button
      type="button"
      class="session-report"
      :class="{ 'is-active': reportsOpen }"
      @click="emit('toggleReports')"
    >
      运行报告
    </button>

    <button class="session-new" type="button" @click="emit('create')">＋ 新建对话</button>

    <div class="session-list">
      <div
        v-for="(session, index) in sessions"
        :key="session.thread_id"
        class="session-item-wrap"
        :class="{ 'is-active': session.thread_id === activeId }"
        :style="{ '--session-tone': sessionTone(index) }"
      >
        <div
          class="session-item"
          role="button"
          tabindex="0"
          @click="emit('open', session.thread_id)"
          @keydown.enter="emit('open', session.thread_id)"
        >
          <span
            class="session-dot"
            :style="markerVars(assistantById(session.assistant_id || '')?.marker || 'teal')"
          />
          <span class="session-item__main">
            <span class="session-item__title-row">
              <span class="session-item__title">
                {{ assistantName(session.assistant_id || "") }}
              </span>
              <AppTooltip :content="statusLabel(session.status)">
                <span
                  class="session-status"
                  :class="statusClass(session.status)"
                  :aria-label="statusLabel(session.status)"
                >
                  <span class="session-status__glyph">{{ statusSymbol(session.status) }}</span>
                </span>
              </AppTooltip>
            </span>
            <span class="session-item__meta">
              <input
                v-if="renameId === session.thread_id"
                ref="renameField"
                :value="renameDraft"
                class="session-item__rename"
                aria-label="对话名称"
                @click.stop
                @input="emit('update:renameDraft', ($event.target as HTMLInputElement).value)"
                @keyup.enter="emit('commitRename')"
                @keyup.esc="emit('cancelRename')"
                @blur="emit('commitRename')"
              />
              <AppTooltip v-else content="双击重命名">
                <span
                  class="session-item__conversation"
                  @dblclick.stop="emit('startRename', session)"
                >
                  {{ displayTitle(session, index) }}
                </span>
              </AppTooltip>
            </span>
          </span>
        </div>
        <AppTooltip content="删除对话">
          <button
            type="button"
            class="session-delete session-delete--card"
            aria-label="删除对话"
            @click.stop="emit('delete', session)"
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14M10 11v6M14 11v6" />
            </svg>
          </button>
        </AppTooltip>
      </div>
      <button
        v-if="hasMoreSessions"
        type="button"
        class="session-more"
        :disabled="loadingSessions"
        @click="emit('loadMore')"
      >
        {{ loadingSessions ? "加载中…" : "加载更多会话" }}
      </button>
    </div>
  </aside>
</template>
