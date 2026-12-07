import { computed, nextTick, onMounted, onUnmounted, ref, watch, type Ref } from "vue"
import { useRouter } from "vue-router"
import { ElMessage } from "element-plus"
import { confirmDecision } from "@/shared/components/patterns/confirm"
import {
  avatarUrl,
  cancelThread,
  createSession,
  deleteThread,
  deleteThreadAttachment,
  hasReportDocument,
  issueLogTicket,
  listSessionPage,
  listThreadLogs,
  pollThread,
  renameThread,
  sendThread,
  streamThread,
  threadLogUrl,
  uploadThreadAttachment,
} from "../api/assistants"
import { reportRoute } from "@/shared/helpers/report-view"
import { attachmentRejectReason } from "../helpers/composer"
import { markerVars } from "../helpers/marker"
import type {
  AssistantCard,
  AssistantThread,
  ThreadAttachment,
  ThreadLog,
  ThreadMessage,
  ThreadToolEvent,
} from "../types"

export function useSessionState(assistants: Ref<AssistantCard[]>) {
  const router = useRouter()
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
  const liveTools = ref<ThreadToolEvent[]>([])
  const streamSeq = ref(0)
  const streamFinished = ref(false)
  const search = ref("")
  const hasMoreSessions = ref(false)
  const loadingSessions = ref(false)
  let searchTimer = 0
  let pollVersion = 0
  let streamGeneration = 0
  let streamActive = false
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
    return assistants.value.find((item) => item.assistant_id === id) || null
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
    if (value === "running") return ""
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
    currentAssistantId.value = assistants.value[0]?.assistant_id || ""
  }

  async function loadAvatars(): Promise<void> {
    for (const assistant of assistants.value) {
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
    () => assistants.value,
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
    messages.value = Array.from(byId.values()).sort(
      (left, right) => (left.id || 0) - (right.id || 0),
    )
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

  function toolStateLabel(state: string): string {
    if (state === "start") return "调用中"
    if (state === "success" || state === "done") return "已完成"
    if (state === "failed" || state === "error") return "失败"
    return state || "已返回"
  }

  function applyToolRow(name: string, state: string): void {
    const label = name || "工具"
    if (state === "start") {
      liveTools.value.push({ name: label, state })
      return
    }
    const open = [...liveTools.value]
      .reverse()
      .find((tool) => tool.name === label && tool.state === "start")
    if (open) open.state = state
    else liveTools.value.push({ name: label, state })
  }

  function stopStreaming(clear = false): void {
    streamGeneration += 1
    streamActive = false
    if (clear) {
      liveText.value = ""
      liveThinking.value = ""
      liveTools.value = []
      streamSeq.value = 0
      streamFinished.value = false
    }
  }

  async function pullStream(): Promise<boolean> {
    const id = activeId.value
    if (!id || streamBusy || streamFinished.value) return false
    streamBusy = true
    try {
      const page = await streamThread(id, streamSeq.value, 10)
      if (id !== activeId.value) return false
      for (const row of page.rows) {
        streamSeq.value = Math.max(streamSeq.value, row.seq)
        if (row.t === "delta") liveText.value += row.text || ""
        else if (row.t === "thinking") liveThinking.value += row.text || ""
        else if (row.t === "tool") applyToolRow(row.name || "", row.state || "")
        else if (row.t === "done") {
          streamFinished.value = true
          stopStreaming()
          await refresh()
          return true
        }
      }
      return true
    } catch {
      return false
    } finally {
      streamBusy = false
    }
  }

  async function pumpStream(generation: number): Promise<void> {
    while (generation === streamGeneration && activeId.value && !streamFinished.value) {
      const before = streamSeq.value
      const ok = await pullStream()
      if (generation !== streamGeneration || streamFinished.value) return
      if (!ok) {
        await new Promise((resolve) => window.setTimeout(resolve, 500))
      } else if (streamSeq.value === before) {
        await new Promise((resolve) => window.setTimeout(resolve, 200))
      }
    }
    if (generation === streamGeneration) streamActive = false
  }

  function startStreaming(reset = false): void {
    if (reset) {
      if (streamActive) return
      liveText.value = ""
      liveThinking.value = ""
      liveTools.value = []
      streamSeq.value = 0
      streamFinished.value = false
    } else if (streamFinished.value || streamActive) {
      return
    }
    streamActive = true
    streamGeneration += 1
    void pumpStream(streamGeneration)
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

  function queueSearch(): void {
    window.clearTimeout(searchTimer)
    searchTimer = window.setTimeout(() => void loadSessions(), 250)
  }

  async function loadSessions(initial = false, append = false): Promise<void> {
    if (initial) loading.value = true
    if (append) loadingSessions.value = true
    try {
      const page = await listSessionPage({
        query: search.value,
        limit: append ? 50 : Math.max(50, sessions.value.length),
        offset: append ? sessions.value.length : 0,
      })
      sessions.value = append ? [...sessions.value, ...page.sessions] : page.sessions
      hasMoreSessions.value = page.has_more
      if (!sessions.value.length) {
        if (search.value.trim()) {
          activeId.value = ""
          messages.value = []
          status.value = "idle"
          stopStreaming(true)
          return
        }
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
      if (append) loadingSessions.value = false
    }
  }

  async function loadMoreSessions(): Promise<void> {
    if (!hasMoreSessions.value || loadingSessions.value) return
    await loadSessions(false, true)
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
    if (await hasReportDocument(activeId.value, reportId)) {
      await router.push(reportRoute(activeId.value, reportId))
      return
    }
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
    window.clearTimeout(searchTimer)
    stopStreaming()
  })
  return {
    sessions,
    activeId,
    messages,
    status,
    currentAssistantId,
    draft,
    pending,
    streamRef,
    liveText,
    liveThinking,
    liveTools,
    search,
    hasMoreSessions,
    loadingSessions,
    uploading,
    loading,
    error,
    menuOpen,
    reportsOpen,
    logs,
    logsLoading,
    logsError,
    avatars,
    hasMore,
    loadingOlder,
    railCollapsed,
    renameId,
    renameDraft,
    activeSession,
    currentAssistant,
    activeTitle,
    groupedLogs,
    assistantById,
    sessionTone,
    assistantName,
    statusLabel,
    statusSymbol,
    statusClass,
    toolStateLabel,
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
    queueSearch,
    loadMoreSessions,
    toggleReports,
    openReport,
  }
}
