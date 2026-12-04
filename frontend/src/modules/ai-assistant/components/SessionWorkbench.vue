<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from "vue"
import { ElMessage } from "element-plus"
import { confirmDecision } from "@/shared/components/patterns/confirm"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import ChatComposer from "./ChatComposer.vue"
import {
  avatarUrl,
  cancelThread,
  createSession,
  deleteThread,
  deleteThreadAttachment,
  issueLogTicket,
  listSessions,
  listThreadLogs,
  pollThread,
  renameThread,
  sendThread,
  streamThread,
  threadLogUrl,
  uploadThreadAttachment,
} from "../api/assistants"
import { attachmentRejectReason } from "../helpers/composer"
import { markerVars } from "../helpers/marker"
import { renderMarkdown } from "../helpers/markdown"
import { clockLabel } from "../helpers/time-label"
import type {
  AssistantCard,
  AssistantThread,
  ThreadAttachment,
  ThreadLog,
  ThreadMessage,
} from "../types"

const props = defineProps<{ assistants: AssistantCard[] }>()

const sessions = ref<AssistantThread[]>([])
const activeId = ref("")
const messages = ref<ThreadMessage[]>([])
const status = ref("idle")
const currentAssistantId = ref("")
const draft = ref("")
const pending = ref<ThreadAttachment[]>([])
const drafts = ref<Record<string, string>>({})
const pendingBySession = ref<Record<string, ThreadAttachment[]>>({})
const streamRef = ref<HTMLElement | null>(null)
const liveText = ref("")
const liveThinking = ref("")
const streamSeq = ref(0)
const streamFinished = ref(false)
let pollVersion = 0
let streamTimer = 0
let streamBusy = false
let selectionEpoch = 0
const uploading = ref(false)
const loading = ref(false)
const error = ref("")
const menuOpen = ref(false)
const reportsOpen = ref(false)
const logs = ref<ThreadLog[]>([])
const logsLoading = ref(false)
const logsError = ref("")
const avatars = ref<Record<string, string>>({})
const hasMore = ref(false)
const nextBefore = ref(0)
const loadingOlder = ref(false)
const olderLoaded = ref(false)
const railCollapsed = ref(false)
const renameId = ref("")
const renameDraft = ref("")
const renameInput = ref<HTMLInputElement | HTMLInputElement[] | null>(null)
let timer = 0
let listTimer = 0

const activeSession = computed(
  () => sessions.value.find((item) => item.thread_id === activeId.value) || null,
)

const currentAssistant = computed(() => assistantById(currentAssistantId.value))

const activeTitle = computed(() => {
  const session = activeSession.value
  if (!session) return "新对话"
  return displayTitle(session, sessions.value.indexOf(session))
})

const groupedLogs = computed(() => {
  const groups = new Map<string, ThreadLog[]>()
  for (const row of logs.value) {
    const key = row.assistant_id || activeSession.value?.assistant_id || ""
    if (!groups.has(key)) groups.set(key, [])
    groups.get(key)!.push(row)
  }
  return Array.from(groups.entries())
})

function assistantById(id: string): AssistantCard | null {
  return props.assistants.find((item) => item.assistant_id === id) || null
}

const SESSION_TONES = [
  "var(--color-teal-49)",
  "var(--color-orange-63)",
  "var(--color-blue-53)",
  "var(--color-purple-56)",
  "var(--color-green-61)",
]

function sessionTone(index: number): string {
  return SESSION_TONES[index % SESSION_TONES.length]
}

function assistantName(id: string): string {
  return assistantById(id)?.display_name || "助手"
}

function statusLabel(value: string): string {
  if (value === "running") return "进行中"
  if (value === "done") return "已完成"
  if (value === "interrupted") return "已中断"
  if (value === "cancelled") return "已取消"
  return "未开始"
}

function statusSymbol(value: string): string {
  if (value === "running") return "▶"
  if (value === "done") return "✓"
  if (value === "interrupted") return "✕"
  if (value === "cancelled") return ""
  return "●"
}

function statusClass(value: string): string {
  if (value === "running") return "session-status--running"
  if (value === "done") return "session-status--done"
  if (value === "interrupted") return "session-status--interrupted"
  if (value === "cancelled") return "session-status--cancelled"
  return "session-status--idle"
}

function isRunning(): boolean {
  return status.value === "running"
}

function attachmentSrc(file: ThreadAttachment): string {
  if (file.thumb_url) return file.thumb_url
  return file.thumb ? `data:image/jpeg;base64,${file.thumb}` : ""
}

function saveDraft(): void {
  if (!activeId.value) return
  drafts.value[activeId.value] = draft.value
  pendingBySession.value[activeId.value] = pending.value
}

function restoreDraft(id: string): void {
  draft.value = drafts.value[id] || ""
  pending.value = pendingBySession.value[id] || []
}

watch(draft, (value) => {
  if (activeId.value) drafts.value[activeId.value] = value
})

watch(
  pending,
  (value) => {
    if (activeId.value) pendingBySession.value[activeId.value] = value
  },
  { deep: true },
)

function syncAssistant(): void {
  const preferred = activeSession.value?.assistant_id || ""
  if (preferred && assistantById(preferred)) {
    currentAssistantId.value = preferred
    return
  }
  currentAssistantId.value = props.assistants[0]?.assistant_id || ""
}

async function loadAvatars(): Promise<void> {
  for (const assistant of props.assistants) {
    if (!assistant.has_avatar) continue
    if (Object.prototype.hasOwnProperty.call(avatars.value, assistant.assistant_id)) continue
    try {
      avatars.value[assistant.assistant_id] = await avatarUrl(assistant.assistant_id)
    } catch {
      avatars.value[assistant.assistant_id] = ""
    }
  }
}

watch(
  () => props.assistants,
  () => void loadAvatars(),
  { immediate: true },
)

function mergeMessages(rows: ThreadMessage[]): void {
  if (!rows.length) return
  if (!rows.some((row) => row.id) || !messages.value.some((row) => row.id)) {
    messages.value = rows
    return
  }
  const byId = new Map<number, ThreadMessage>()
  for (const row of messages.value) {
    if (row.id) byId.set(row.id, row)
  }
  for (const row of rows) {
    if (row.id) byId.set(row.id, row)
  }
  messages.value = Array.from(byId.values()).sort((left, right) => (left.id || 0) - (right.id || 0))
}

async function refresh(): Promise<void> {
  const id = activeId.value
  if (!id) return
  const version = ++pollVersion
  try {
    const detail = await pollThread(id, { limit: 50 })
    if (version !== pollVersion || id !== activeId.value) return
    error.value = ""
    mergeMessages(detail.messages)
    status.value = detail.status
    if (detail.status === "running") startStreaming()
    else stopStreaming(true)
    if (!olderLoaded.value) {
      hasMore.value = detail.has_more
      nextBefore.value = detail.next_before
    }
    const session = sessions.value.find((item) => item.thread_id === id)
    if (session) session.status = detail.status
  } catch (e) {
    if (version === pollVersion && id === activeId.value) {
      error.value = e instanceof Error ? e.message : "会话加载失败"
    }
  }
}

function stopStreaming(clear = false): void {
  if (streamTimer) {
    window.clearInterval(streamTimer)
    streamTimer = 0
  }
  if (clear) {
    liveText.value = ""
    liveThinking.value = ""
    streamSeq.value = 0
    streamFinished.value = false
  }
}

async function pullStream(): Promise<void> {
  const id = activeId.value
  if (!id || streamBusy || streamFinished.value) return
  streamBusy = true
  try {
    const page = await streamThread(id, streamSeq.value)
    if (id !== activeId.value) return
    for (const row of page.rows) {
      streamSeq.value = Math.max(streamSeq.value, row.seq)
      if (row.t === "delta") liveText.value += row.text || ""
      else if (row.t === "thinking") liveThinking.value += row.text || ""
      else if (row.t === "done") {
        streamFinished.value = true
        stopStreaming()
        await refresh()
        return
      }
    }
  } catch {
    // 流文件尚未生成或暂时不可读时继续轮询
  } finally {
    streamBusy = false
  }
}

function startStreaming(reset = false): void {
  if (streamFinished.value) return
  if (reset) {
    liveText.value = ""
    liveThinking.value = ""
    streamSeq.value = 0
    streamFinished.value = false
  }
  if (streamTimer) return
  streamTimer = window.setInterval(() => void pullStream(), 400)
  void pullStream()
}

async function loadOlder(): Promise<void> {
  const id = activeId.value
  if (!id || !hasMore.value || !nextBefore.value || loadingOlder.value) return
  const scroller = streamRef.value
  const anchor = scroller ? scroller.scrollHeight - scroller.scrollTop : 0
  const epoch = selectionEpoch
  loadingOlder.value = true
  try {
    const page = await pollThread(id, { before: nextBefore.value, limit: 50 })
    if (epoch !== selectionEpoch || id !== activeId.value) return
    mergeMessages(page.messages)
    hasMore.value = page.has_more
    nextBefore.value = page.next_before
    olderLoaded.value = true
    await nextTick()
    if (scroller && scroller.isConnected) {
      scroller.scrollTop = scroller.scrollHeight - anchor
    }
  } catch (e) {
    if (id === activeId.value) {
      ElMessage.error(e instanceof Error ? e.message : "更早消息加载失败")
    }
  } finally {
    loadingOlder.value = false
  }
}

async function loadSessions(initial = false): Promise<void> {
  if (initial) loading.value = true
  try {
    sessions.value = await listSessions()
    if (!sessions.value.length) {
      sessions.value = [await createSession()]
    }
    const activeMissing =
      !activeId.value || !sessions.value.some((item) => item.thread_id === activeId.value)
    if (activeMissing) {
      activeId.value = sessions.value[0].thread_id
      selectionEpoch += 1
      restoreDraft(activeId.value)
      syncAssistant()
      await refresh()
    } else if (initial) {
      await refresh()
    }
  } catch (e) {
    error.value = e instanceof Error ? e.message : "会话列表加载失败"
  } finally {
    if (initial) loading.value = false
  }
}

async function openSession(id: string): Promise<void> {
  if (id === activeId.value) return
  saveDraft()
  stopStreaming(true)
  pending.value = []
  activeId.value = id
  pollVersion += 1
  selectionEpoch += 1
  error.value = ""
  messages.value = []
  hasMore.value = false
  nextBefore.value = 0
  olderLoaded.value = false
  restoreDraft(id)
  syncAssistant()
  await refresh()
  if (reportsOpen.value) await loadLogs()
}

async function createNew(): Promise<void> {
  try {
    saveDraft()
    stopStreaming(true)
    const created = await createSession()
    sessions.value = [created, ...sessions.value]
    activeId.value = created.thread_id
    pollVersion += 1
    selectionEpoch += 1
    draft.value = ""
    pending.value = []
    messages.value = []
    hasMore.value = false
    nextBefore.value = 0
    olderLoaded.value = false
    syncAssistant()
    await refresh()
  } catch (e) {
    ElMessage.error(e instanceof Error ? e.message : "新建会话失败")
  }
}

async function deleteSession(session: AssistantThread): Promise<void> {
  const id = session.thread_id
  const title = displayTitle(session, sessions.value.indexOf(session))
  const confirmed = await confirmDecision({
    title: "删除对话",
    message: `删除「${title}」？消息记录一并删除，不可恢复。`,
    severity: "danger",
    confirmText: "删除",
  })
  if (!confirmed) return
  try {
    await deleteThread(id)
  } catch (e) {
    ElMessage.error(e instanceof Error ? e.message : "删除失败")
    return
  }
  const wasActive = activeId.value === id
  sessions.value = sessions.value.filter((item) => item.thread_id !== id)
  delete drafts.value[id]
  delete pendingBySession.value[id]
  if (renameId.value === id) renameId.value = ""
  if (!wasActive) return
  if (!sessions.value.length) {
    await createNew()
    return
  }
  activeId.value = sessions.value[0].thread_id
  pollVersion += 1
  selectionEpoch += 1
  messages.value = []
  hasMore.value = false
  nextBefore.value = 0
  olderLoaded.value = false
  restoreDraft(activeId.value)
  syncAssistant()
  await refresh()
}

function displayTitle(session: AssistantThread, index: number): string {
  return session.title || `对话 ${index + 1}`
}

function startRename(session: AssistantThread): void {
  renameId.value = session.thread_id
  renameDraft.value = session.title || ""
  void nextTick(() => {
    const target = Array.isArray(renameInput.value) ? renameInput.value[0] : renameInput.value
    target?.focus()
  })
}

async function commitRename(): Promise<void> {
  const id = renameId.value
  if (!id) return
  const title = renameDraft.value.trim()
  renameId.value = ""
  try {
    const updated = await renameThread(id, title)
    const session = sessions.value.find((item) => item.thread_id === id)
    if (session) session.title = updated.title
  } catch (e) {
    ElMessage.error(e instanceof Error ? e.message : "重命名失败")
  }
}

function cancelRename(): void {
  renameId.value = ""
}

function switchAssistant(id: string): void {
  if (isRunning()) {
    ElMessage.warning("这一轮还在跑，结束后再切换助手")
    return
  }
  currentAssistantId.value = id
  menuOpen.value = false
}

async function send(): Promise<void> {
  const id = activeId.value
  if (!id || isRunning() || uploading.value) return
  const ids = pending.value.map((item) => item.id)
  const text = draft.value.trim()
  if (!text && !ids.length) return
  try {
    await sendThread(id, text, ids, currentAssistantId.value)
  } catch (e) {
    ElMessage.error(e instanceof Error ? e.message : "发送失败")
    return
  }
  draft.value = ""
  drafts.value[id] = ""
  pending.value = pending.value.filter((item) => !ids.includes(item.id))
  pendingBySession.value[id] = pending.value
  status.value = "running"
  startStreaming(true)
  await refresh()
}

async function cancel(): Promise<void> {
  if (!activeId.value) return
  await cancelThread(activeId.value)
  await refresh()
}

async function pickFiles(files: File[]): Promise<void> {
  const id = activeId.value
  if (!id) return
  for (const file of files) {
    const reason = attachmentRejectReason(file, pending.value.length)
    if (reason) {
      ElMessage.warning(`${file.name}：${reason}`)
      continue
    }
    uploading.value = true
    try {
      const row = await uploadThreadAttachment(id, file)
      pending.value = [...pending.value, row]
    } catch (e) {
      ElMessage.error(e instanceof Error ? e.message : `${file.name} 上传失败`)
    } finally {
      uploading.value = false
    }
  }
}

async function removePending(id: number): Promise<void> {
  if (!activeId.value) return
  await deleteThreadAttachment(activeId.value, id).catch(() => undefined)
  pending.value = pending.value.filter((item) => item.id !== id)
}

async function loadLogs(): Promise<void> {
  if (!activeId.value) return
  logsLoading.value = true
  logsError.value = ""
  try {
    logs.value = await listThreadLogs(activeId.value)
  } catch (e) {
    logs.value = []
    logsError.value = e instanceof Error ? e.message : "报告加载失败"
  } finally {
    logsLoading.value = false
  }
}

async function toggleReports(): Promise<void> {
  reportsOpen.value = !reportsOpen.value
  if (reportsOpen.value) await loadLogs()
}

async function openReport(reportId: string): Promise<void> {
  if (!activeId.value || !reportId) return
  try {
    const ticket = await issueLogTicket(activeId.value, reportId)
    window.open(threadLogUrl(activeId.value, reportId, ticket), "_blank")
  } catch (e) {
    ElMessage.error(e instanceof Error ? e.message : "打开报告失败")
  }
}

onMounted(async () => {
  await loadSessions(true)
  timer = window.setInterval(() => void refresh(), 2000)
  listTimer = window.setInterval(() => void loadSessions(), 5000)
})

onUnmounted(() => {
  window.clearInterval(timer)
  window.clearInterval(listTimer)
  stopStreaming()
})
</script>

<template>
  <div
    class="session-workbench"
    :class="{ 'is-reports-open': reportsOpen, 'is-rail-collapsed': railCollapsed }"
  >
    <aside v-if="!railCollapsed" class="session-rail">
      <div class="session-rail__head">
        <h2>对话窗口</h2>
        <div class="session-rail__tools">
          <span>{{ sessions.length }} 个</span>
          <AppTooltip content="收起会话栏">
            <button
              type="button"
              class="rail-icon"
              aria-label="收起会话栏"
              @click="railCollapsed = true"
            >
              ‹
            </button>
          </AppTooltip>
        </div>
      </div>

      <button
        type="button"
        class="session-report"
        :class="{ 'is-active': reportsOpen }"
        @click="toggleReports"
      >
        运行报告
      </button>

      <button class="session-new" type="button" @click="createNew">＋ 新建对话</button>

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
            @click="openSession(session.thread_id)"
            @keydown.enter="openSession(session.thread_id)"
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
                  ref="renameInput"
                  v-model="renameDraft"
                  class="session-item__rename"
                  aria-label="对话名称"
                  @click.stop
                  @keyup.enter="commitRename"
                  @keyup.esc="cancelRename"
                  @blur="commitRename"
                />
                <AppTooltip v-else content="双击重命名">
                  <span class="session-item__conversation" @dblclick.stop="startRename(session)">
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
              @click.stop="deleteSession(session)"
            >
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14M10 11v6M14 11v6" />
              </svg>
            </button>
          </AppTooltip>
        </div>
      </div>
    </aside>

    <section class="session-pane">
      <header class="session-head">
        <AppTooltip v-if="railCollapsed" content="展开会话栏">
          <button
            type="button"
            class="rail-icon rail-icon--expand"
            aria-label="展开会话栏"
            @click="railCollapsed = false"
          >
            ›
          </button>
        </AppTooltip>

        <div class="session-head__title">
          <span class="session-title">{{ activeTitle }}</span>
        </div>
      </header>

      <div ref="streamRef" class="session-stream">
        <button
          v-if="hasMore"
          type="button"
          class="session-older"
          :disabled="loadingOlder"
          @click="loadOlder"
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
              @click="openReport(item.report_id || '')"
            >
              运行报告
            </button>
          </div>
        </div>
        <div
          v-if="liveText || liveThinking"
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
            <div v-if="liveThinking" class="msg-thinking">{{ liveThinking }}</div>
            <div
              v-if="liveText"
              class="msg-bubble msg-bubble--md"
              v-html="renderMarkdown(liveText)"
            />
          </div>
        </div>
        <p v-if="isRunning() && !liveText" class="session-running-line">这一轮还在跑</p>
      </div>

      <div class="session-composer">
        <ChatComposer
          v-model="draft"
          :attachments="pending"
          :running="isRunning()"
          :locked="false"
          :uploading="uploading"
          @pick-files="pickFiles"
          @remove-attachment="removePending"
          @send="send"
          @cancel="cancel"
        >
          <template #before-send>
            <button
              type="button"
              class="assistant-switch assistant-switch--composer"
              :disabled="isRunning()"
              @click="menuOpen = !menuOpen"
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
            @click="switchAssistant(assistant.assistant_id)"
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

    <aside v-if="reportsOpen" class="session-reports">
      <div class="session-reports__head">
        <div>
          <strong>运行报告</strong>
          <span>按回答它的助手分开保存</span>
        </div>
        <button type="button" class="session-report-x" @click="reportsOpen = false">×</button>
      </div>
      <div class="session-reports__body">
        <p v-if="logsLoading" class="session-empty">正在加载报告…</p>
        <p v-else-if="logsError" class="session-empty">{{ logsError }}</p>
        <p v-else-if="!logs.length" class="session-empty">这个会话还没有报告。</p>
        <template v-else>
          <div v-for="[assistantId, rows] in groupedLogs" :key="assistantId" class="report-group">
            <div class="report-group__head">
              <span
                class="report-dot"
                :style="markerVars(assistantById(assistantId)?.marker || 'teal')"
              />
              <strong>{{ assistantName(assistantId) }}</strong>
              <span>{{ rows.length }} 份</span>
            </div>
            <button
              v-for="row in rows"
              :key="row.report_id || row.summary"
              type="button"
              class="report-item"
              :disabled="row.writing || !row.report_id"
              @click="openReport(row.report_id)"
            >
              <span>{{ row.summary || "运行报告" }}</span>
              <em>{{ row.writing ? "还在写" : row.created_at }}</em>
            </button>
          </div>
        </template>
      </div>
    </aside>
  </div>
</template>

<style src="../chat-markdown.css"></style>

<style scoped>
.session-workbench {
  display: grid;
  grid-template-columns: minmax(220px, 260px) minmax(0, 1fr);
  min-height: 560px;
  height: calc(100vh - 180px);
  border: 2px solid var(--ink);
  border-radius: 2px;
  background: var(--color-white);
  box-shadow: 4px 4px 0 0 color-mix(in srgb, var(--c-ai) 25%, transparent);
  overflow: hidden;
}

.session-workbench.is-reports-open {
  grid-template-columns: minmax(220px, 260px) minmax(0, 1fr) minmax(260px, 300px);
}

.session-workbench.is-rail-collapsed {
  grid-template-columns: minmax(0, 1fr);
}

.session-workbench.is-rail-collapsed.is-reports-open {
  grid-template-columns: minmax(0, 1fr) minmax(260px, 300px);
}

.session-rail {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-sm);
  padding: var(--app-space-md);
  border-right: 1.5px solid var(--app-border-strong);
  min-height: 0;
}

.session-rail__head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--app-space-sm);
}

.session-rail__head h2 {
  margin: 0;
  font-size: var(--app-size-md);
  font-weight: var(--app-font-weight-bold);
}

.session-rail__head span {
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
}

.session-new,
.session-report {
  min-height: 30px;
  padding: 0 var(--app-space-sm);
  border: 1.5px solid var(--color-indigo-13-a18);
  border-radius: 2px;
  background: var(--color-white);
  color: var(--ink);
  font-family: inherit;
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-bold);
  cursor: pointer;
  transition:
    background-color var(--app-duration-fast) var(--app-ease),
    transform var(--app-duration-fast) var(--app-ease),
    box-shadow var(--app-duration-fast) var(--app-ease);
}

.session-new:hover,
.session-report:hover {
  transform: translate(-1px, -1px);
  box-shadow: 2px 2px 0 0 color-mix(in srgb, var(--assistant-marker) 30%, transparent);
}

.session-new:active,
.session-report:active {
  transform: translate(1px, 1px);
  box-shadow: none;
}

.session-new:focus-visible,
.session-report:focus-visible {
  outline: 2px solid var(--c-dashboard);
  outline-offset: 2px;
}

.session-list {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-sm);
  overflow: auto;
  min-height: 0;
}

.session-item {
  display: flex;
  gap: var(--app-space-sm);
  align-items: flex-start;
  width: 100%;
  padding: var(--app-space-sm) var(--app-space-xl) var(--app-space-sm) var(--app-space-sm);
  border: 1.5px solid var(--app-border-strong);
  border-radius: 2px;
  background: color-mix(in srgb, var(--session-tone) 10%, var(--color-white));
  color: var(--app-text-primary);
  font-size: var(--app-size-14);
  text-align: left;
  cursor: pointer;
}

.session-item-wrap {
  position: relative;
}

.session-item-wrap.is-active .session-item {
  border: 2px solid var(--ink);
  box-shadow: 2px 2px 0 0 color-mix(in srgb, var(--assistant-marker) 25%, transparent);
}

.session-dot {
  width: 9px;
  height: 9px;
  margin-top: 6px;
  border: 1px solid var(--ink);
  border-radius: 50%;
  background: var(--assistant-marker);
  flex: none;
}

.session-item__main {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.session-item__title-row {
  display: flex;
  gap: var(--app-space-xs);
  align-items: center;
  min-width: 0;
}

.session-item__title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-bold);
}

.session-item__rename {
  flex: 1;
  min-width: 0;
  min-height: 26px;
  padding: 0 var(--app-space-xs);
  border: 1.5px solid var(--ink);
  border-radius: 2px;
  background: var(--color-white);
  color: var(--app-text-primary);
  font-family: inherit;
  font-size: var(--app-size-14);
}

.session-item__meta {
  display: flex;
  gap: var(--app-space-xs);
  align-items: center;
  min-width: 0;
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
}

.session-item__conversation {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  color: var(--app-text-secondary);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-status {
  display: inline-grid;
  place-items: center;
  flex: none;
  width: 18px;
  height: 18px;
  border: 1px solid currentColor;
  border-radius: 2px;
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-bold);
  line-height: 1;
}

.session-status--running {
  color: var(--assistant-marker-amber);
  background: color-mix(in srgb, var(--assistant-marker-amber) 14%, var(--color-white));
}

.session-status__glyph {
  line-height: 1;
}

.session-status--running .session-status__glyph {
  transform: scale(0.62);
}

.session-status--done {
  color: var(--app-status-success-text);
  background: color-mix(in srgb, var(--app-status-success-text) 12%, var(--color-white));
}

.session-status--interrupted {
  color: var(--app-status-danger-text);
  background: color-mix(in srgb, var(--app-status-danger-text) 12%, var(--color-white));
}

.session-status--cancelled {
  color: transparent;
  border-color: var(--app-text-secondary);
  background: var(--app-text-secondary);
}

.session-status--idle {
  color: var(--color-blue-53);
  border-color: transparent;
  background: transparent;
}

.session-pane {
  display: flex;
  flex-direction: column;
  min-width: 0;
  min-height: 0;
}

.session-head {
  position: relative;
  display: flex;
  gap: var(--app-space-sm);
  align-items: center;
  flex-wrap: wrap;
  padding: var(--app-space-sm) var(--app-space-md);
  border-bottom: 1.5px solid var(--app-border-strong);
}

.session-rail__tools {
  display: flex;
  align-items: center;
  gap: var(--app-space-xs);
}

.rail-icon {
  display: grid;
  place-items: center;
  width: 26px;
  height: 26px;
  padding: 0;
  border: 1.5px solid var(--app-border-strong);
  border-radius: 2px;
  background: var(--color-white);
  color: var(--ink);
  font-size: var(--app-size-md);
  line-height: 1;
  cursor: pointer;
}

.rail-icon--expand {
  margin-right: var(--app-space-xs);
}

.session-head__title {
  display: flex;
  flex: 1;
  min-width: 0;
}

.session-title {
  max-width: 100%;
  padding: 0;
  overflow: hidden;
  border: 0;
  background: transparent;
  color: var(--app-text-primary);
  font-family: inherit;
  font-size: var(--app-size-md);
  font-weight: var(--app-font-weight-bold);
  text-align: left;
  text-overflow: ellipsis;
  white-space: nowrap;
  cursor: text;
}

.session-title-input {
  width: min(360px, 60vw);
  height: 32px;
  padding: 0 var(--app-space-sm);
  border: 1.5px solid var(--ink);
  border-radius: 2px;
  background: var(--color-white);
  color: var(--app-text-primary);
  font-family: inherit;
  font-size: var(--app-size-md);
  font-weight: var(--app-font-weight-bold);
}

.session-delete {
  display: grid;
  place-items: center;
  width: 22px;
  height: 22px;
  padding: 0;
  border: 1.5px solid var(--app-border-strong);
  border-radius: 2px;
  background: var(--color-white);
  color: var(--app-status-danger-text);
  cursor: pointer;
}

.session-delete--card {
  position: absolute;
  top: var(--app-space-xs);
  right: var(--app-space-xs);
}

.session-delete svg {
  width: 13px;
  height: 13px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.session-report.is-active {
  border-color: var(--ink);
  background: color-mix(in srgb, var(--c-ai) 10%, var(--color-white));
  box-shadow: 2px 2px 0 0 color-mix(in srgb, var(--assistant-marker) 30%, transparent);
}

.assistant-switch {
  display: inline-flex;
  gap: var(--app-space-xs);
  align-items: center;
  min-height: 34px;
  padding: 0 var(--app-space-sm);
  border: 2px solid var(--ink);
  border-radius: 2px;
  background: var(--color-white);
  font-weight: var(--app-font-weight-bold);
  cursor: pointer;
}

.assistant-switch:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.assistant-ava {
  display: grid;
  place-items: center;
  width: 26px;
  height: 26px;
  overflow: hidden;
  border: 1.5px solid var(--ink);
  border-radius: 50%;
  background: var(--assistant-marker);
}

.assistant-ava img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.assistant-menu {
  position: absolute;
  right: var(--app-space-md);
  bottom: calc(100% + var(--app-space-xs));
  left: auto;
  z-index: 20;
  display: flex;
  flex-direction: column;
  gap: var(--app-space-xs);
  width: min(320px, 80vw);
  max-height: 320px;
  overflow: auto;
  padding: var(--app-space-xs);
  border: 2px solid var(--ink);
  border-radius: 2px;
  background: var(--color-white);
  box-shadow: 4px 4px 0 0 color-mix(in srgb, var(--ink) 18%, transparent);
}

.assistant-row {
  display: flex;
  gap: var(--app-space-sm);
  align-items: center;
  padding: var(--app-space-xs);
  border: 1.5px solid transparent;
  border-radius: 2px;
  background: var(--color-white);
  text-align: left;
  cursor: pointer;
}

.assistant-row:hover {
  border-color: var(--app-border-strong);
  background: var(--app-bg-subtle);
}

.assistant-row.is-current {
  border-color: var(--color-teal-49);
  background: color-mix(in srgb, var(--color-teal-49) 16%, var(--color-white));
}

.assistant-row__text {
  display: flex;
  flex-direction: column;
  gap: 1px;
  min-width: 0;
}

.assistant-row__text em {
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
  font-style: normal;
}

.session-composer {
  position: relative;
  display: flex;
  gap: var(--app-space-sm);
  align-items: flex-end;
  padding: var(--app-space-sm) var(--app-space-md);
  border-top: 1.5px solid var(--app-border-strong);
  background: var(--color-white);
}

.session-composer :deep(.chat-composer) {
  position: static;
  flex: 1;
  min-width: 0;
  padding: 0;
}

.assistant-switch--composer {
  flex: none;
  height: 36px;
  min-height: 36px;
}

.assistant-switch__name {
  max-width: 140px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-stream {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--app-space-sm);
  padding: var(--app-space-md);
  overflow: auto;
  min-height: 0;
}

.session-older {
  align-self: center;
  min-height: 30px;
  padding: 0 var(--app-space-md);
  border: 1.5px solid var(--app-border-strong);
  border-radius: 2px;
  background: var(--color-white);
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
  cursor: pointer;
}

.session-empty {
  margin: auto;
  color: var(--app-text-secondary);
  text-align: center;
}

.msg {
  display: flex;
  gap: var(--app-space-sm);
  align-items: flex-start;
}

.msg--user {
  flex-direction: row-reverse;
}

.msg-avatar {
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  overflow: hidden;
  border: 2px solid var(--ink);
  border-radius: 50%;
  background: var(--assistant-marker);
  flex: none;
}

.msg-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.msg-wrap {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-xs);
  max-width: min(78%, 680px);
  min-width: 0;
}

.msg--assistant .msg-wrap {
  max-width: 100%;
}

.msg--user .msg-wrap {
  align-items: flex-end;
}

.msg-head {
  display: flex;
  gap: var(--app-space-xs);
  align-items: center;
  flex-wrap: wrap;
}

.msg-head strong {
  font-size: var(--app-size-xs);
}

.msg-model,
.msg-head time {
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
}

.msg-bubble {
  padding: var(--app-space-sm) var(--app-space-md);
  border: 2px solid var(--ink);
  border-radius: 2px;
  background: var(--color-white);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-normal);
  white-space: pre-wrap;
  word-break: break-word;
}

.msg--assistant .msg-bubble {
  border-color: color-mix(in srgb, var(--color-green-61) 35%, var(--color-white));
  background: color-mix(in srgb, var(--color-green-61) 12%, var(--color-white));
}

.msg--user .msg-bubble {
  border-color: color-mix(in srgb, var(--color-blue-53) 35%, var(--color-white));
  background: color-mix(in srgb, var(--color-blue-53) 10%, var(--color-white));
}

.msg-bubble--md {
  white-space: normal;
}

.msg-files {
  display: flex;
  gap: var(--app-space-xs);
  flex-wrap: wrap;
}

.msg-file {
  padding: 0 var(--app-space-xs);
  border: 1px solid var(--app-border-strong);
  border-radius: 2px;
  font-size: var(--app-size-xs);
}

.msg-thumb {
  width: 96px;
  height: 96px;
  border: 2px solid var(--app-border-strong);
  border-radius: 2px;
  background: var(--app-bg-subtle);
  cursor: zoom-in;
}

.msg-thumb :deep(img) {
  object-fit: cover;
}

.msg--live .msg-bubble {
  border-color: var(--app-border-strong);
}

.msg-live {
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
}

.msg-thinking {
  padding: var(--app-space-xs) var(--app-space-sm);
  border: 1px solid var(--app-border-strong);
  border-radius: 2px;
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
  white-space: pre-wrap;
}

.msg-report {
  align-self: flex-start;
  padding: 0 var(--app-space-xs);
  border: 1px solid var(--app-border-strong);
  border-radius: 2px;
  background: var(--color-white);
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
  cursor: pointer;
}

.session-running-line {
  margin: 0;
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
}

.session-reports {
  display: flex;
  flex-direction: column;
  min-height: 0;
  border-left: 1.5px solid var(--app-border-strong);
}

.session-reports__head {
  display: flex;
  gap: var(--app-space-sm);
  padding: var(--app-space-sm);
  border-bottom: 1.5px solid var(--app-border-strong);
}

.session-reports__head strong {
  display: block;
}

.session-reports__head span {
  display: block;
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
}

.session-report-x {
  margin-left: auto;
  width: 24px;
  height: 24px;
  border: 1px solid var(--app-border-strong);
  border-radius: 2px;
  background: var(--color-white);
  cursor: pointer;
}

.session-reports__body {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-md);
  padding: var(--app-space-sm);
  overflow: auto;
}

.report-group {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-xs);
}

.report-group__head {
  display: flex;
  gap: var(--app-space-xs);
  align-items: center;
  font-size: var(--app-size-xs);
}

.report-dot {
  width: 8px;
  height: 8px;
  border: 1px solid var(--ink);
  border-radius: 50%;
  background: var(--assistant-marker);
}

.report-group__head span:last-child {
  margin-left: auto;
  color: var(--app-text-secondary);
}

.report-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: var(--app-space-xs);
  border: 1px solid var(--app-border-strong);
  border-radius: 2px;
  background: var(--color-white);
  text-align: left;
  cursor: pointer;
}

.report-item:disabled {
  cursor: default;
  opacity: 0.65;
}

.report-item em {
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
  font-style: normal;
}

@media (max-width: 1100px) {
  .session-workbench,
  .session-workbench.is-reports-open {
    grid-template-columns: 1fr;
    height: auto;
  }

  .session-rail {
    border-right: 0;
    border-bottom: 1.5px solid var(--app-border-strong);
  }

  .session-reports {
    border-left: 0;
    border-top: 1.5px solid var(--app-border-strong);
  }
}
</style>
