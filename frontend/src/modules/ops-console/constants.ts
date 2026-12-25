import type { OpsIdentity, OpsModelKind, OpsStatusFilter } from "./types"

export const OPS_PAGE_TITLE = "用户管理"
export const OPS_PAGE_SUBTITLE = "运营后台：停用 / 启用账号，重置一次性密码；可对本页勾选批量停用"
export const OPS_PAGE_ICON = "users"
export const OPS_PAGE_ICON_GRADIENT =
  "linear-gradient(135deg,var(--c-ops),var(--app-status-danger))"

export const OPS_FILTER_TABS: { key: OpsStatusFilter; label: string }[] = [
  { key: "all", label: "全部" },
  { key: "active", label: "启用" },
  { key: "inactive", label: "停用" },
]

export const OPS_KEYWORD_PLACEHOLDER = "搜索账号或邮箱"

export const OPS_IDENTITY_LABELS: Record<OpsIdentity, string> = {
  superuser: "超级管理员",
  operator: "运营",
  user: "普通用户",
}

export const OPS_DEFAULT_PAGE_SIZE = 10
export const OPS_KEYWORD_DEBOUNCE_MS = 300

export const OPS_TABLE_COLUMNS = [
  { label: "", prop: "_select", width: 52, align: "center", headerAlign: "center", icon: "☑" },
  {
    label: "账号",
    prop: "user",
    icon: "👤",
    minWidth: 240,
    align: "left",
    headerAlign: "center",
    showOverflowTooltip: false,
  },
  {
    label: "身份",
    prop: "identity",
    icon: "🆔",
    width: 122,
    align: "center",
    headerAlign: "center",
  },
  {
    label: "状态",
    prop: "is_active",
    icon: "🔘",
    width: 100,
    align: "center",
    headerAlign: "center",
  },
  {
    label: "注册",
    prop: "date_joined",
    icon: "🕐",
    minWidth: 150,
    align: "center",
    headerAlign: "center",
  },
  {
    label: "最后登录",
    prop: "last_login",
    icon: "🕓",
    minWidth: 150,
    align: "center",
    headerAlign: "center",
  },
  { label: "操作", prop: "actions", icon: "⚙", width: 110, align: "center", headerAlign: "center" },
]

export const OPS_EMPTY_TEXT = {
  noData: "没有符合条件的账号",
  hint: "换个关键字或筛选条件试试",
}

export const OPS_DISABLE_HINT =
  "停用后该账号将无法再登录。对方下一次请求会看到 10 秒退出提示，停用前的登录状态立即作废。"
export const OPS_BATCH_DISABLE_HINT =
  "只停用当前页已勾选、且你能管理的账号。历史记录保留，之后可以再启用。"
export const OPS_PURGE_HINT =
  "只删除账号本身。项目、任务、缺陷仍保留，但不再归属任何账号。不可恢复，对方只能重新注册。"
export const OPS_PURGE_CONFIRM_PREFIX = "注销"
export const OPS_BATCH_OUTCOME_LABELS = {
  disabled: "已停用",
  skipped: "已是停用",
  rejected: "未停用",
} as const
export const OPS_RESET_HINT = "新密码由服务端生成，只在本次显示一次，请立即转告对方。"
export const OPS_MODEL_PAGE_SIZE = 10
export const OPS_MODEL_COLUMNS = [
  {
    label: "模型",
    prop: "model",
    minWidth: 240,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "厂商",
    prop: "provider",
    minWidth: 150,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "类型",
    prop: "model_kind",
    minWidth: 100,
    align: "center",
    headerAlign: "center",
    showOverflowTooltip: false,
  },
  {
    label: "输入格式",
    prop: "input_types",
    minWidth: 160,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "最新修改时间",
    prop: "updated_at",
    minWidth: 175,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "操作",
    prop: "actions",
    minWidth: 132,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
]

export function modelInputFormatsLabel(inputTypes?: string[] | null): string {
  const values = (inputTypes || []).map((value) => String(value || "").trim()).filter(Boolean)
  if (!values.length) return "—"
  const normalized = values.map((value) => value.toLowerCase())
  const labels: string[] = []
  if (normalized.includes("text/plain")) labels.push("文本")
  if (normalized.some((value) => value.startsWith("image/"))) labels.push("图片")
  const extras = values.filter((_, index) => {
    const value = normalized[index] || ""
    return value !== "text/plain" && !value.startsWith("image/")
  })
  labels.push(...Array.from(new Set(extras)))
  return labels.length ? labels.join("、") : "—"
}

export const OPS_MODEL_KIND_TABS: { key: OpsModelKind | "all"; label: string }[] = [
  { key: "all", label: "全部" },
  { key: "chat", label: "聊天" },
  { key: "embedding", label: "向量" },
]

export function isVisibleModelKind(kind?: string | null): kind is OpsModelKind {
  return kind === "chat" || kind === "embedding"
}

export function modelKindLabel(kind?: string | null): string {
  if (kind === "chat") return "聊天"
  if (kind === "embedding") return "向量"
  return "—"
}

export const OPS_GRANT_HINT = "对方将能进入运营后台，查看账号并停用、重置普通用户。"
export const OPS_REVOKE_HINT = "对方将失去运营入口；已打开的页面会在下一次操作时失效。"

export type TypeChipTone = "neutral" | "warning" | "info"

export function identityTone(identity: OpsIdentity): TypeChipTone {
  if (identity === "superuser") return "info"
  if (identity === "operator") return "warning"
  return "neutral"
}

export function modelKindTone(kind?: string | null): TypeChipTone {
  if (kind === "embedding") return "info"
  return "neutral"
}
