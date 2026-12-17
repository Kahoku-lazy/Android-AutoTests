import { ref, computed, onActivated, onDeactivated, onMounted, onUnmounted } from "vue"
import { ElMessage } from "element-plus"
import {
  listTasks,
  deleteTask,
  deleteTasks,
  clearTasks,
  rerunTask,
  cancelTask,
  getTaskStats,
} from "../api/tasks"
import { useFilterTabs } from "@/shared/composables/useFilterTabs"
import {
  TASK_FILTER_TABS,
  TASK_STATUS_GROUPS,
  TASK_STATUS_GROUPS_DEFAULT_OPEN,
  canRerunTask,
  taskStatusTone,
  type TaskStatusTone,
} from "../constants"
import type { TaskRecord, TaskStats, WorkflowFilterOption } from "@/shared/types/ai"

const POLL_INTERVAL_MS = 10000

const TERMINAL_STATUSES = new Set([
  "completed",
  "success",
  "failed",
  "interrupted",
  "cancelled",
  "paused",
])

function isPageHidden(): boolean {
  return typeof document !== "undefined" && document.hidden
}

export function useTaskList() {
  const tasks = ref<TaskRecord[]>([])
  const workflows = ref<WorkflowFilterOption[]>([])
  const stats = ref<TaskStats | null>(null)
  const loading = ref(false)
  const error = ref("")
  const rerunningId = ref<number | null>(null)
  const cancellingId = ref<number | null>(null)
  let pollTimer: ReturnType<typeof setInterval> | null = null

  let inFlight = 0

  let deactivated = false

  let activatedOnce = false

  const { activeFilter, filterTabs, filteredItems } = useFilterTabs(
    tasks,
    TASK_FILTER_TABS,
    () => true,
  )

  const groupedByStatus = computed(() =>
    TASK_STATUS_GROUPS.map((group) => ({
      ...group,
      items: filteredItems.value.filter((t: TaskRecord) => taskStatusTone(t.status) === group.key),
    })).filter((group) => group.items.length > 0),
  )

  const expandedGroups = ref<TaskStatusTone[]>([...TASK_STATUS_GROUPS_DEFAULT_OPEN])

  const emptyCopy = computed(() => {
    if (!tasks.value.length) {
      return { text: "还没有工作流任务", hint: "点「新建任务」选择工作流、用例与设备" }
    }
    return { text: "该筛选下还没有任务", hint: "切换工作流或执行状态" }
  })

  function stopPoll() {
    if (pollTimer) {
      clearInterval(pollTimer)
      pollTimer = null
    }
  }

  function hasActiveTasks(): boolean {
    return tasks.value.some((t) => !TERMINAL_STATUSES.has((t.status || "").toLowerCase()))
  }

  function schedulePoll() {
    stopPoll()

    if (deactivated || isPageHidden()) return
    if (hasActiveTasks()) {
      pollTimer = setInterval(() => load(true), POLL_INTERVAL_MS)
    }
  }

  async function loadStats() {
    try {
      const data = await getTaskStats()
      if (data.status && data.data) stats.value = data.data
    } catch {}
  }

  async function load(silent = false) {
    if (silent && inFlight > 0) return
    inFlight += 1
    if (!silent) loading.value = true
    error.value = ""
    try {
      const data = await listTasks()
      if (data.status && data.data) {
        tasks.value = data.data.tasks
        workflows.value = data.data.workflows || []
        if (data.data.stats) stats.value = data.data.stats
        schedulePoll()
        if (!data.data.stats) await loadStats()
      } else {
        error.value = data.message || "加载失败"
      }
    } catch {
      error.value = "加载任务列表失败，请检查网络连接"
    } finally {
      inFlight -= 1
      loading.value = false
    }
  }

  function onVisibilityChange(): void {
    if (isPageHidden()) {
      stopPoll()
      return
    }
    if (!deactivated && hasActiveTasks()) {
      void load(true)
    }
  }

  async function remove(task: TaskRecord) {
    try {
      const data = await deleteTask(task.id)
      if (data.status) {
        tasks.value = tasks.value.filter((t) => t.id !== task.id)
        schedulePoll()
        await loadStats()
        ElMessage.success("已删除")
      } else {
        ElMessage.error(data.message || "删除失败")
      }
    } catch {
      ElMessage.error("删除失败，请检查网络连接")
    }
  }

  async function clearAll() {
    try {
      const data = await clearTasks()
      if (data.status) {
        tasks.value = []
        stopPoll()
        await loadStats()
        ElMessage.success("已清空任务卡片")
      } else {
        ElMessage.error(data.message || "清空失败")
      }
    } catch {
      ElMessage.error("清空失败，请检查网络连接")
    }
  }

  async function removeSelected(
    ids: number[],
  ): Promise<{ deleted: number; failed: number } | null> {
    if (!ids.length) return null
    try {
      const data = await deleteTasks(ids)
      if (!data.status) {
        ElMessage.error(data.message || "删除失败")
        return null
      }
      const result = { deleted: data.data?.deleted ?? 0, failed: data.data?.failed ?? 0 }
      await load()
      if (result.failed) {
        ElMessage.warning(`已删除 ${result.deleted} 条，${result.failed} 条失败`)
      } else {
        ElMessage.success(`已删除 ${result.deleted} 条任务`)
      }
      return result
    } catch {
      ElMessage.error("删除失败，请检查网络连接")
      return null
    }
  }

  async function rerun(task: TaskRecord) {
    if (rerunningId.value != null) return
    if (!canRerunTask(task.status)) {
      ElMessage.warning("待执行或执行中的任务不能重新执行")
      return
    }
    rerunningId.value = task.id
    try {
      const data = await rerunTask(task.id)
      if (data.status) {
        ElMessage.success("已新建任务并重新执行")
        await load(true)
      } else {
        ElMessage.error(data.message || "重新执行失败")
      }
    } catch {
      ElMessage.error("重新执行失败，请检查网络连接")
    }
    rerunningId.value = null
  }

  async function cancel(task: TaskRecord) {
    if (cancellingId.value != null) return
    if (taskStatusTone(task.status) !== "running") {
      ElMessage.warning("只有运行中的任务可以关闭")
      return
    }
    cancellingId.value = task.id
    try {
      const data = await cancelTask(task.id)
      if (data.status) {
        ElMessage.success("已关闭任务")
        await load(true)
      } else {
        ElMessage.error(data.message || "关闭失败")
      }
    } catch {
      ElMessage.error("关闭失败，请检查网络连接")
    }
    cancellingId.value = null
  }

  onMounted(() => {
    void load()
    if (typeof document !== "undefined") {
      document.addEventListener("visibilitychange", onVisibilityChange)
    }
  })
  onDeactivated(() => {
    deactivated = true
    stopPoll()
  })
  onActivated(() => {
    if (!activatedOnce) {
      activatedOnce = true
      return
    }
    deactivated = false

    void load(true)
  })
  onUnmounted(() => {
    stopPoll()
    if (typeof document !== "undefined") {
      document.removeEventListener("visibilitychange", onVisibilityChange)
    }
  })

  return {
    tasks,
    workflows,
    stats,
    loading,
    error,
    load,
    rerunningId,
    cancellingId,
    activeFilter,
    filterTabs,
    filteredItems,
    groupedByStatus,
    expandedGroups,
    emptyCopy,
    remove,
    removeSelected,
    clearAll,
    rerun,
    cancel,
  }
}
