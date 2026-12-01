<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from "vue"
import { useRoute, useRouter } from "vue-router"
import { ElMessage, ElMessageBox } from "element-plus"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import { formatApiError } from "@/shared/api-client"
import AssistantLanePanel from "./components/AssistantLanePanel.vue"
import ChatComposer from "./components/ChatComposer.vue"
import ThreadLogPanel from "./components/ThreadLogPanel.vue"
import {
  cancelThread,
  createThread,
  deleteThread,
  deleteThreadAttachment,
  getAssistant,
  listThreadLogs,
  listThreads,
  pollThread,
  renameThread,
  sendThread,
  issueLogTicket,
  threadLogUrl,
  uploadThreadAttachment,
} from "./api/assistants"
import { formatBytes, attachmentRejectReason } from "./helpers/composer"
import { markerVars } from "./helpers/marker"
import { renderMarkdown } from "./helpers/markdown"
import { clockLabel } from "./helpers/time-label"
import { threadStatusLabel } from "./helpers/thread-status"
import type {
  AssistantCard,
  AssistantThread,
  ThreadAttachment,
  ThreadLog,
  ThreadMessage,
} from "./types"
import "./tokens.css"

const route = useRoute()
const router = useRouter()
const assistantId = String(route.params.assistantId || "")
const marker = String(route.query.marker || "teal")
const assistantName = String(route.query.name || "") || "对话"
const threads = ref<AssistantThread[]>([])
const currentId = ref("")
const messages = ref<ThreadMessage[]>([])
const logs = ref<ThreadLog[]>([])
const logsOpen = ref(false)
const logsLoading = ref(false)
const logsError = ref("")
const status = ref("idle")
const draft = ref("")
const card = ref<AssistantCard | null>(null)
const pending = ref<ThreadAttachment[]>([])
const uploading = ref(false)
const anchor = ref<HTMLElement | null>(null)
let timer = 0

const statusLabel = computed(() => threadStatusLabel(status.value))
const assistantLocked = computed(
  () => Boolean(card.value) && (card.value?.release_state || "") !== "published",
)
const iconStyle = computed(() => ({
  background: "linear-gradient(135deg, var(--assistant-marker), var(--assistant-marker-soft))",
}))

function hasImage(item: ThreadMessage): boolean {
  return Boolean(item.attachments?.some((file) => file.kind === "image"))
}

async function refresh(): Promise<void> {
  if (!currentId.value) return
  const wasRunning = status.value === "running"
  const detail = await pollThread(currentId.value)
  messages.value = detail.messages
  status.value = detail.status
  const lane = threads.value.find((item) => item.thread_id === currentId.value)
  if (lane) lane.status = detail.status

  if (logsOpen.value && wasRunning && detail.status !== "running") await loadLogs()
}

async function openLane(threadId: string): Promise<void> {
  await discardPending()
  currentId.value = threadId
  messages.value = []
  logs.value = []
  if (logsOpen.value) await loadLogs()
  await refresh()
}

async function discardPending(): Promise<void> {
  const threadId = currentId.value
  const rows = pending.value
  pending.value = []
  if (!threadId || rows.length === 0) return
  await Promise.all(
    rows.map((row) => deleteThreadAttachment(threadId, row.id).catch(() => undefined)),
  )
}

async function pickFiles(files: File[]): Promise<void> {
  if (!currentId.value) return
  for (const file of files) {
    const reason = attachmentRejectReason(file, pending.value.length)
    if (reason) {
      ElMessage.warning(`${file.name}：${reason}`)
      continue
    }
    uploading.value = true
    try {
      const row = await uploadThreadAttachment(currentId.value, file)
      pending.value = [...pending.value, row]
    } catch (e) {
      ElMessage.error(formatApiError(e as never, `${file.name} 上传失败`))
    } finally {
      uploading.value = false
    }
  }
}

async function removePending(id: number): Promise<void> {
  const threadId = currentId.value
  if (!threadId) return
  try {
    await deleteThreadAttachment(threadId, id)
  } catch (e) {
    ElMessage.error(formatApiError(e as never, "移除附件失败"))
  }
  pending.value = pending.value.filter((item) => item.id !== id)
}

async function addLane(): Promise<void> {
  const created = await createThread(assistantId)
  threads.value = await listThreads(assistantId)
  await openLane(created.thread_id)
}

async function send(): Promise<void> {
  const text = draft.value.trim()
  const ids = pending.value.map((item) => item.id)
  if (!text && ids.length === 0) return
  if (!currentId.value || status.value === "running" || uploading.value) return
  if (assistantLocked.value) {
    ElMessage.warning("这个助手还是草稿，发布后才能对话")
    return
  }
  try {
    await sendThread(currentId.value, text, ids)
  } catch (e) {
    ElMessage.error(formatApiError(e as never, "发送失败"))
    return
  }
  if (draft.value.trim() === text) draft.value = ""
  pending.value = pending.value.filter((item) => !ids.includes(item.id))
  status.value = "running"
  await refresh().catch(() => undefined)
}

async function toggleLogs(): Promise<void> {
  if (logsOpen.value) {
    logsOpen.value = false
    return
  }
  logsOpen.value = true
  await loadLogs()
}

async function loadLogs(): Promise<void> {
  if (!currentId.value) return
  logsLoading.value = true
  logsError.value = ""
  try {
    logs.value = await listThreadLogs(currentId.value)
  } catch (e) {
    logs.value = []
    logsError.value = formatApiError(e as never, "日志加载失败")
  } finally {
    logsLoading.value = false
  }
}

async function openLog(item: ThreadLog): Promise<void> {
  if (item.writing || !item.report_id) return
  const ticket = await issueLogTicket(currentId.value, item.report_id)
  window.open(threadLogUrl(currentId.value, item.report_id, ticket), "_blank")
}

async function cancel(): Promise<void> {
  if (!currentId.value) return
  await cancelThread(currentId.value)
  await refresh()
}

async function renameLane(id: string, title: string): Promise<void> {
  try {
    const updated = await renameThread(id, title)
    const lane = threads.value.find((item) => item.thread_id === id)
    if (lane) lane.title = updated.title
  } catch (e) {
    ElMessage.error(formatApiError(e as never, "重命名失败"))
  }
}

async function removeLane(id: string): Promise<void> {
  const lane = threads.value.find((item) => item.thread_id === id)
  const name = lane?.title || "该对话"
  try {
    await ElMessageBox.confirm(`删除「${name}」？消息记录一并删除，不可恢复。`, "删除对话", {
      type: "warning",
      confirmButtonText: "删除",
      cancelButtonText: "取消",
    })
  } catch {
    return
  }
  try {
    await deleteThread(id)
  } catch (e) {
    ElMessage.error(formatApiError(e as never, "删除失败"))
    return
  }
  threads.value = await listThreads(assistantId)
  if (currentId.value !== id) return
  if (threads.value.length) await openLane(threads.value[0].thread_id)
  else await addLane()
}

function back(): void {
  void router.push({ name: "ai-assistant" })
}

watch(
  () => messages.value.length,
  async () => {
    await nextTick()
    const scroller = anchor.value?.closest(".doc-body")
    if (scroller instanceof HTMLElement) scroller.scrollTop = scroller.scrollHeight
  },
)

async function loadCard(): Promise<void> {
  try {
    card.value = await getAssistant(assistantId)
  } catch {
    card.value = null
  }
}

onMounted(async () => {
  void loadCard()
  threads.value = await listThreads(assistantId)
  if (threads.value.length === 0) await addLane()
  else await openLane(threads.value[0].thread_id)
  timer = window.setInterval(() => void refresh(), 2000)
})

onUnmounted(() => window.clearInterval(timer))
</script>

<template>
  <div
    class="doc-page doc-page--fixed wb-shell ai-assistant-page ai-chat"
    :style="markerVars(marker)"
  >
    <WorkbenchHeader :title="assistantName" icon="bot" :icon-gradient="iconStyle.background" />

    <div class="doc-body">
      <div class="ai-chat__toolbar">
        <DoodleBtn tone="paper" @click="back">‹ 返回助手</DoodleBtn>
        <DoodleBtn tone="paper" :aria-expanded="logsOpen" @click="toggleLogs">日志</DoodleBtn>
      </div>

      <div class="ai-chat__body" :class="{ 'is-logs-open': logsOpen }">
        <AssistantLanePanel
          :lanes="threads"
          :current-id="currentId"
          @create="addLane"
          @open="openLane"
          @rename="renameLane"
          @remove="removeLane"
        >
          <ThreadLogPanel
            v-if="logsOpen"
            :logs="logs"
            :loading="logsLoading"
            :error="logsError"
            @open="openLog"
            @retry="loadLogs"
            @close="logsOpen = false"
          />
        </AssistantLanePanel>

        <section class="ai-chat__pane">
          <div class="ai-chat__meta">
            <span class="ai-chat__status" :data-state="status">{{ statusLabel }}</span>
            <span class="ai-chat__meta-text">{{ messages.length }} 条消息</span>
          </div>

          <p v-if="assistantLocked" class="ai-chat__notice">
            <span>这个助手还是草稿，发布后才能对话。</span>
            <button type="button" class="ai-chat__notice-link" @click="back">回助手页发布</button>
          </p>

          <div class="ai-chat__stream">
            <p v-if="!messages.length" class="ai-chat__empty">
              这个对话栏还没有消息，发送第一句开始。
            </p>
            <div
              v-for="(item, index) in messages"
              :key="index"
              class="ai-chat__row"
              :class="`ai-chat__row--${item.role}`"
            >
              <div class="ai-chat__bubble-wrap">
                <div
                  v-if="item.role === 'assistant' && item.content"
                  class="ai-chat__bubble ai-chat__bubble--md"
                  v-html="renderMarkdown(item.content)"
                />
                <p v-else-if="item.content" class="ai-chat__bubble">{{ item.content }}</p>
                <ul v-if="item.attachments?.length" class="ai-chat__files">
                  <li
                    v-for="file in item.attachments"
                    :key="file.id"
                    class="ai-chat__file"
                    :class="`ai-chat__file--${file.kind}`"
                  >
                    <img
                      v-if="file.kind === 'image'"
                      class="ai-chat__file-thumb"
                      :src="`data:image/jpeg;base64,${file.thumb}`"
                      :alt="file.name"
                    />
                    <span class="ai-chat__file-name">{{ file.name }}</span>
                    <span class="ai-chat__file-size">{{ formatBytes(file.size) }}</span>
                  </li>
                </ul>
                <p v-if="hasImage(item)" class="ai-chat__file-note">图片内容不会传给模型</p>
                <time v-if="item.created_at" class="ai-chat__time" :datetime="item.created_at">
                  {{ clockLabel(item.created_at) }}
                </time>
              </div>
            </div>
            <p v-if="status === 'running'" class="ai-chat__running">这一轮还在跑</p>
            <div ref="anchor" class="ai-chat__anchor" aria-hidden="true" />
          </div>

          <ChatComposer
            v-model="draft"
            :attachments="pending"
            :running="status === 'running'"
            :locked="assistantLocked"
            :uploading="uploading"
            @pick-files="pickFiles"
            @remove-attachment="removePending"
            @send="send"
            @cancel="cancel"
          />
        </section>
      </div>
    </div>
  </div>
</template>

<style src="./chat.style.css" scoped></style>
<style src="./chat-markdown.css"></style>
