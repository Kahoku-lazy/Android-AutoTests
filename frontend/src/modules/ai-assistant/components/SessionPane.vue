<script setup lang="ts">
import AppTooltip from "@/shared/components/AppTooltip.vue"
import { clockLabel } from "../helpers/time-label"
import { renderMarkdown } from "@/shared/helpers/markdown"
import ChatComposer from "./ChatComposer.vue"
import type { AssistantCard, ThreadAttachment, ThreadMessage, ThreadToolEvent } from "../types"

defineProps<{
  assistants: AssistantCard[]
  activeTitle: string
  railCollapsed: boolean
  messages: ThreadMessage[]
  hasMore: boolean
  loadingOlder: boolean
  loading: boolean
  error: string
  avatars: Record<string, string>
  liveText: string
  liveThinking: string
  liveTools: ThreadToolEvent[]
  toolStateLabel: (state: string) => string
  running: boolean
  currentAssistant: AssistantCard | null
  currentAssistantId: string
  draft: string
  pending: ThreadAttachment[]
  uploading: boolean
  menuOpen: boolean
  assistantById: (id: string) => AssistantCard | null
  assistantName: (id: string) => string
  attachmentSrc: (file: ThreadAttachment) => string
  markerVars: (marker: string) => Record<string, string>
}>()

const emit = defineEmits<{
  "expandRail": []
  "loadOlder": []
  "openReport": [reportId: string]
  "update:draft": [value: string]
  "pickFiles": [files: File[]]
  "removeAttachment": [id: number]
  "send": []
  "cancel": []
  "toggleMenu": []
  "switchAssistant": [id: string]
}>()
</script>

<template>
  <section class="session-pane">
    <header class="session-head">
      <AppTooltip v-if="railCollapsed" content="展开会话栏">
        <button
          type="button"
          class="rail-icon rail-icon--expand"
          aria-label="展开会话栏"
          @click="emit('expandRail')"
        >
          ›
        </button>
      </AppTooltip>

      <div class="session-head__title">
        <span class="session-title">{{ activeTitle }}</span>
      </div>
    </header>

    <div class="session-stream">
      <button
        v-if="hasMore"
        type="button"
        class="session-older"
        :disabled="loadingOlder"
        @click="emit('loadOlder')"
      >
        {{ loadingOlder ? "加载中…" : "加载更早消息" }}
      </button>
      <p v-if="error" class="session-empty">{{ error }}</p>
      <p v-else-if="loading" class="session-empty">正在加载会话…</p>
      <p v-else-if="!messages.length" class="session-empty">
        还没有消息。选一位助手，开始这个会话。
      </p>
      <div
        v-for="(item, index) in messages"
        :key="index"
        class="msg"
        :class="`msg--${item.role}`"
        :style="markerVars(assistantById(item.assistant_id || '')?.marker || 'teal')"
      >
        <span v-if="item.role === 'assistant'" class="msg-avatar">
          <img
            v-if="avatars[item.assistant_id || '']"
            :src="avatars[item.assistant_id || '']"
            alt=""
          />
        </span>
        <div class="msg-wrap">
          <div v-if="item.role === 'assistant'" class="msg-head">
            <strong>{{ assistantName(item.assistant_id || "") }}</strong>
            <time>{{ clockLabel(item.created_at) }}</time>
          </div>
          <details v-if="item.role === 'assistant' && item.tools?.length" class="msg-tools-panel">
            <summary>工具调用 · {{ item.tools.length }}</summary>
            <ul>
              <li v-for="(tool, toolIndex) in item.tools" :key="toolIndex">
                <span>{{ tool.name || "工具" }}</span>
                <em>{{ toolStateLabel(tool.state) }}</em>
              </li>
            </ul>
          </details>
          <details v-if="item.role === 'assistant' && item.thinking" class="msg-thinking-panel">
            <summary>思考过程</summary>
            <pre>{{ item.thinking }}</pre>
          </details>
          <div
            v-if="item.role === 'assistant'"
            class="msg-bubble msg-bubble--md"
            v-html="renderMarkdown(item.content)"
          />
          <div v-else class="msg-bubble">{{ item.content }}</div>
          <div v-if="item.attachments?.length" class="msg-files">
            <template v-for="file in item.attachments" :key="file.id">
              <el-image
                v-if="file.kind === 'image' && attachmentSrc(file)"
                class="msg-thumb"
                :src="attachmentSrc(file)"
                :preview-src-list="[attachmentSrc(file)]"
                fit="cover"
                lazy
                :alt="file.name"
              />
              <span v-else class="msg-file">{{ file.name }}</span>
            </template>
          </div>
          <button
            v-if="item.role === 'assistant' && item.report_id"
            type="button"
            class="msg-report"
            @click="emit('openReport', item.report_id || '')"
          >
            运行报告
          </button>
        </div>
      </div>
      <div
        v-if="liveText || liveThinking || liveTools.length"
        class="msg msg--assistant msg--live"
        :style="markerVars(currentAssistant?.marker || 'teal')"
      >
        <span class="msg-avatar">
          <img
            v-if="currentAssistant && avatars[currentAssistant.assistant_id]"
            :src="avatars[currentAssistant.assistant_id]"
            alt=""
          />
        </span>
        <div class="msg-wrap">
          <div class="msg-head">
            <strong>{{ currentAssistant?.display_name || "助手" }}</strong>
            <span class="msg-live">正在输出</span>
            <time>{{ clockLabel(new Date().toISOString()) }}</time>
          </div>
          <details v-if="liveTools.length" class="msg-tools-panel">
            <summary>工具调用 · {{ liveTools.length }}</summary>
            <ul>
              <li v-for="(tool, toolIndex) in liveTools" :key="toolIndex">
                <span>{{ tool.name || "工具" }}</span>
                <em>{{ toolStateLabel(tool.state) }}</em>
              </li>
            </ul>
          </details>
          <div v-if="liveThinking" class="msg-thinking">{{ liveThinking }}</div>
          <div
            v-if="liveText"
            class="msg-bubble msg-bubble--md"
            v-html="renderMarkdown(liveText)"
          />
        </div>
      </div>
      <p v-if="running && !liveText" class="session-running-line">这一轮还在跑</p>
    </div>

    <div class="session-composer">
      <ChatComposer
        :model-value="draft"
        :attachments="pending"
        :running="running"
        :locked="false"
        :uploading="uploading"
        @update:model-value="emit('update:draft', $event)"
        @pick-files="emit('pickFiles', $event)"
        @remove-attachment="emit('removeAttachment', $event)"
        @send="emit('send')"
        @cancel="emit('cancel')"
      >
        <template #before-send>
          <button
            type="button"
            class="assistant-switch assistant-switch--composer"
            :disabled="running"
            @click="emit('toggleMenu')"
          >
            <span class="assistant-ava" :style="markerVars(currentAssistant?.marker || 'teal')">
              <img
                v-if="currentAssistant && avatars[currentAssistant.assistant_id]"
                :src="avatars[currentAssistant.assistant_id]"
                alt=""
              />
            </span>
            <span class="assistant-switch__name">{{
              currentAssistant?.display_name || "选择助手"
            }}</span>
            <span class="assistant-caret">▾</span>
          </button>
        </template>
      </ChatComposer>

      <div v-if="menuOpen" class="assistant-menu">
        <button
          v-for="assistant in assistants"
          :key="assistant.assistant_id"
          type="button"
          class="assistant-row"
          :class="{ 'is-current': assistant.assistant_id === currentAssistantId }"
          @click="emit('switchAssistant', assistant.assistant_id)"
        >
          <span class="assistant-ava" :style="markerVars(assistant.marker)">
            <img
              v-if="avatars[assistant.assistant_id]"
              :src="avatars[assistant.assistant_id]"
              alt=""
            />
          </span>
          <span class="assistant-row__text">
            <strong>{{ assistant.display_name }}</strong>
            <em
              >{{ assistant.model_name
              }}{{ assistant.agent_kind ? ` · ${assistant.agent_kind}` : "" }}</em
            >
          </span>
        </button>
      </div>
    </div>
  </section>
</template>
