import type { OpsIdentity, OpsStatusFilter } from "./types"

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
export const OPS_CREDENTIAL_MODEL_COLUMNS = [
  {
    label: "模型",
    prop: "model_id",
    minWidth: 220,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "显示名称",
    prop: "display_name",
    minWidth: 180,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "模型族",
    prop: "model_kind",
    minWidth: 120,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "模型实现标识",
    prop: "model_class",
    minWidth: 170,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "向量维度",
    prop: "dimensions",
    minWidth: 110,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "凭证名称",
    prop: "credential_name",
    minWidth: 160,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "API 协议",
    prop: "api_protocol",
    minWidth: 130,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "API 地址",
    prop: "base_url",
    minWidth: 260,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "归属方",
    prop: "owned_by",
    minWidth: 120,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "拉取时间",
    prop: "fetched_at",
    minWidth: 175,
    align: "left",
    headerAlign: "left",
    showOverflowTooltip: false,
  },
  {
    label: "操作",
    prop: "actions",
    minWidth: 96,
    align: "center",
    headerAlign: "center",
    showOverflowTooltip: false,
  },
]

const API_PROTOCOL_LABELS: Record<string, string> = {
  openai_compatible: "OpenAI 兼容",
  dashscope: "DashScope",
  deepseek: "DeepSeek",
  anthropic: "Anthropic",
  gemini: "Gemini",
  ollama: "Ollama",
}

export function apiProtocolLabel(protocol?: string | null): string {
  const value = String(protocol || "")
  return API_PROTOCOL_LABELS[value] || value || "—"
}

export const MODEL_KIND_OPTIONS = [
  { value: "chat", label: "聊天（chat）" },
  { value: "embedding", label: "向量（embedding）" },
]

const MODEL_CLASS_OPTIONS_BY_KIND: Record<string, { value: string; label: string }[]> = {
  chat: [
    "openai_chat",
    "openai_response",
    "dashscope_chat",
    "deepseek_chat",
    "anthropic_chat",
    "gemini_chat",
    "minimax_chat",
    "moonshot_chat",
    "ollama_chat",
    "volcengine_chat",
    "xai_chat",
  ].map((value) => ({ value, label: value })),
  embedding: [
    "openai_embedding",
    "dashscope_embedding",
    "gemini_embedding",
    "ollama_embedding",
  ].map((value) => ({ value, label: value })),
}

export function modelClassOptions(
  kind?: string | null,
  current?: string | null,
): { value: string; label: string }[] {
  const key = String(kind || "")
  const base = MODEL_CLASS_OPTIONS_BY_KIND[key]
    ? [...MODEL_CLASS_OPTIONS_BY_KIND[key]]
    : Object.values(MODEL_CLASS_OPTIONS_BY_KIND)
        .flat()
        .filter(
          (item, index, list) => list.findIndex((other) => other.value === item.value) === index,
        )
  const value = String(current || "")
  if (value && !base.some((item) => item.value === value)) {
    base.push({ value, label: value })
  }
  return base
}

export function isKnownModelClassForOtherKind(
  kind?: string | null,
  modelClass?: string | null,
): boolean {
  const value = String(modelClass || "")
  if (!value) return false
  const key = String(kind || "")
  return Object.entries(MODEL_CLASS_OPTIONS_BY_KIND).some(
    ([candidateKind, options]) =>
      candidateKind !== key && options.some((item) => item.value === value),
  )
}

export const OPS_GRANT_HINT = "对方将能进入运营后台，查看账号并停用、重置普通用户。"
export const OPS_REVOKE_HINT = "对方将失去运营入口；已打开的页面会在下一次操作时失效。"

export type TypeChipTone = "neutral" | "warning" | "info"

export function identityTone(identity: OpsIdentity): TypeChipTone {
  if (identity === "superuser") return "info"
  if (identity === "operator") return "warning"
  return "neutral"
}
