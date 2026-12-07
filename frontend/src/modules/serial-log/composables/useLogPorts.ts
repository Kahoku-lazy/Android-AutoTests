import { onBeforeUnmount, ref } from "vue"
import { ElMessage } from "element-plus"
import { confirmDecision } from "@/shared/components/patterns/confirm"
import { fetchLogPortLines, fetchLogPorts, toggleLogPort } from "../api"
import type { LogPortLine, LogPortRow } from "../api"
import {
  LOG_AUTO_REFRESH_MS,
  LOG_DISABLE_WARNING,
  LOG_TAIL_DEFAULT,
} from "../helpers/log-port-lines"
import { PORTS_IP_COPIED, PORTS_IP_COPY_FAILED } from "../constants"
import { formatApiError } from "@/shared/api-client"

export function useLogPorts() {
  const ports = ref<LogPortRow[]>([])
  const listenIp = ref("")
  const loading = ref(false)
  const loadError = ref("")
  const togglingPort = ref<number | null>(null)

  const drawerVisible = ref(false)
  const activePort = ref<LogPortRow | null>(null)
  const lines = ref<LogPortLine[]>([])
  const linesLoading = ref(false)
  const conclusion = ref("")
  const note = ref("")
  const lineCount = ref(0)
  const rawLineCount = ref(0)
  const tail = ref(LOG_TAIL_DEFAULT)
  const autoRefresh = ref(false)
  let timer: ReturnType<typeof setInterval> | null = null

  async function loadPorts(): Promise<void> {
    loading.value = true
    loadError.value = ""
    try {
      const data = await fetchLogPorts()
      if (data.status) {
        ports.value = (data.data?.ports || []) as LogPortRow[]
        listenIp.value = data.data?.listen_ip || ""
      } else {
        loadError.value = data.message || "端口列表加载失败"
      }
    } catch (e) {
      loadError.value = formatApiError(e, "端口列表加载失败")
    } finally {
      loading.value = false
    }
  }

  async function setEnabled(row: LogPortRow, enabled: boolean): Promise<void> {
    if (togglingPort.value === row.port) return
    if (!enabled) {
      const confirmed = await confirmDecision({
        title: "关闭监听",
        message: LOG_DISABLE_WARNING,
        severity: "warning",
        confirmText: "关闭监听",
      })
      if (!confirmed) return
    }
    togglingPort.value = row.port
    try {
      const data = await toggleLogPort(row.port, enabled)
      if (data.status && data.data) {
        const updated = data.data
        row.enabled = updated.enabled
        row.listening = updated.listening
        row.note = updated.note
        if (updated.enabled && !updated.listening) {
          ElMessage.error(updated.note || `端口 ${row.port} 监听失败`)
        } else {
          ElMessage.success(
            updated.enabled
              ? `端口 ${row.port} 已开始监听`
              : `端口 ${row.port} 已停止监听并释放端口`,
          )
        }
      } else {
        ElMessage.error(data.message || "操作失败")
      }
    } catch (e) {
      ElMessage.error(formatApiError(e, "操作失败"))
    } finally {
      togglingPort.value = null
    }
  }

  async function copyIp(): Promise<void> {
    if (!listenIp.value) return
    try {
      await navigator.clipboard.writeText(listenIp.value)
      ElMessage.success(PORTS_IP_COPIED)
    } catch {
      ElMessage.error(PORTS_IP_COPY_FAILED)
    }
  }

  async function refreshLines(): Promise<void> {
    const row = activePort.value
    if (!row) return

    if (linesLoading.value) return
    linesLoading.value = true
    try {
      const data = await fetchLogPortLines(row.port, tail.value)
      if (data.status && data.data) {
        const payload = data.data
        lines.value = payload.lines || []
        conclusion.value = payload.conclusion
        note.value = payload.note
        lineCount.value = payload.line_count
        rawLineCount.value = payload.raw_line_count
      } else {
        note.value = data.message || "日志读取失败"
        lines.value = []
      }
    } catch (e) {
      note.value = formatApiError(e, "日志读取失败")
      lines.value = []
    } finally {
      linesLoading.value = false
    }
  }

  function stopTimer(): void {
    if (timer) {
      clearInterval(timer)
      timer = null
    }
  }

  function syncTimer(): void {
    stopTimer()
    if (autoRefresh.value && drawerVisible.value) {
      timer = setInterval(() => void refreshLines(), LOG_AUTO_REFRESH_MS)
    }
  }

  async function openLog(row: LogPortRow): Promise<void> {
    activePort.value = row
    drawerVisible.value = true
    await refreshLines()
    syncTimer()
  }

  function closeLog(): void {
    drawerVisible.value = false
    autoRefresh.value = false
    stopTimer()
  }

  function onAutoRefreshChange(value: boolean): void {
    autoRefresh.value = value
    syncTimer()
  }

  onBeforeUnmount(stopTimer)

  return {
    ports,
    listenIp,
    loading,
    loadError,
    togglingPort,
    loadPorts,
    setEnabled,
    copyIp,
    drawerVisible,
    activePort,
    lines,
    linesLoading,
    conclusion,
    note,
    lineCount,
    rawLineCount,
    tail,
    autoRefresh,
    openLog,
    closeLog,
    refreshLines,
    onAutoRefreshChange,
  }
}
