import { formatDateTime } from "@/shared/helpers/datetime"
import type { BugCategory, BugStatus } from "./types"

export const BUG_PAGE_HEADER = {
  title: "BUG单管理",
  subtitle: "任务清单里的错误集中登记：UI 自动化与测试用例编写分开追踪",
  icon: "bug",
  iconGradient: "linear-gradient(135deg, var(--c-runner), var(--c-report))",
}

export const BUG_CATEGORY_LABELS: Record<BugCategory, string> = {
  ui_automation: "UI 自动化",
  case_authoring: "测试用例编写",
  requirement_breakdown: "需求拆解",
}

export const BUG_STATUS_LABELS: Record<BugStatus, string> = {
  open: "待处理",
  resolved: "已解决",
  ignored: "已忽略",
}

export const BUG_STATUS_OPTIONS: { value: BugStatus; label: string }[] = [
  { value: "open", label: BUG_STATUS_LABELS.open },
  { value: "resolved", label: BUG_STATUS_LABELS.resolved },
  { value: "ignored", label: BUG_STATUS_LABELS.ignored },
]

export const BUG_TASK_STATUS_LABELS: Record<string, string> = {
  failed: "任务失败",
  interrupted: "已中断",
  completed: "已完成",
  cancelled: "已取消",
  running: "执行中",
  pending: "待执行",
}

export const BUG_CATEGORY_OPTIONS: { value: BugCategory | "all"; label: string }[] = [
  { value: "all", label: "全部 BUG" },
  { value: "ui_automation", label: BUG_CATEGORY_LABELS.ui_automation },
  { value: "case_authoring", label: BUG_CATEGORY_LABELS.case_authoring },
  { value: "requirement_breakdown", label: BUG_CATEGORY_LABELS.requirement_breakdown },
]

export const BUG_TABLE_COLUMNS = [
  { title: "BUG 编号", dataIndex: "bug_no", minWidth: 210 },
  { title: "分类", dataIndex: "category", minWidth: 140, align: "center" },
  { title: "标题", dataIndex: "title", minWidth: 265 },
  { title: "关联任务", dataIndex: "task_id", minWidth: 120, align: "center" },
  { title: "创建人", dataIndex: "created_by_name", minWidth: 100, align: "center" },
  { title: "状态", dataIndex: "status", minWidth: 100, align: "center" },
  { title: "操作", dataIndex: "actions", minWidth: 90, align: "center" },
]

export const BUG_PAGE_SIZE_OPTIONS = [10, 20, 50]

export const BUG_KEYWORD_PLACEHOLDER = "搜索 BUG 标题 / 任务编号 / BUG 编号"
export const BUG_STATUS_PLACEHOLDER = "全部状态"

export const BUG_EMPTY_TEXT = {
  noData: "暂无 BUG 单",
  hint: "失败任务会自动登记；历史任务可点「同步历史错误」补录",
}

export const BUG_SYNC = {
  running: "同步中…",
  empty: "没有新的历史错误",
  done: "历史错误已同步",
}

export const BUG_CLEAR = {
  title: "调试 · 清空 BUG",
  action: "调试 · 清空",
  message: "将删除全部 BUG 单，且不可恢复；可用「同步历史错误」重新补录。确认清空？",
  confirmText: "清空",
  done: "已清空 BUG 单",
  failed: "清空 BUG 单失败，请检查网络连接",
}

export function bugStatusClass(status: string): string {
  return `is-${status || "open"}`
}

export function bugCategoryClass(category: string): string {
  return category === "case_authoring" ? "is-case" : "is-ui"
}

export const BUG_KIND_LABELS: Record<string, string> = {
  verdict: "步骤未通过",
  provider: "模型拒绝",
  device: "设备命令失败",
  platform: "平台错误",
  interrupted: "已中断",
}

export function bugKindLabel(kind: string): string {
  return BUG_KIND_LABELS[kind] || kind || "未记录"
}

export function bugTaskLabel(taskId: number | string): string {
  return `#${taskId}`
}

export function bugTaskStatusLabel(status: string): string {
  return BUG_TASK_STATUS_LABELS[status] || status || "—"
}

export function formatBugTime(iso: string): string {
  if (!iso) return "—"
  const text = formatDateTime(iso, { precision: "minute" })
  return text === "—" ? iso : text
}
