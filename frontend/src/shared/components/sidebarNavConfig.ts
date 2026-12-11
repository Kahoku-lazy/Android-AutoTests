export interface NavItem {
  path: string
  icon: string
  label: string

  isDev?: boolean

  badge?: string
  badgeClass?: string
  children?: NavItem[]
}

export interface NavCategory {
  key: string
  label: string
  items: NavItem[]

  requiresOperator?: boolean
}

export const NAV_CATEGORIES: NavCategory[] = [
  {
    key: "main",
    label: "",
    items: [{ path: "/dashboard", icon: "layout-dashboard", label: "仪表盘" }],
  },
  {
    key: "ai",

    label: "",
    items: [{ path: "/ai-assistant", icon: "bot", label: "平台助手" }],
  },
  {
    key: "data",
    label: "功能",
    items: [
      { path: "/devices", icon: "smartphone", label: "设备管理" },
      { path: "/knowledge-search", icon: "book-open", label: "知识库" },
      { path: "/serial-log", icon: "terminal", label: "串口日志" },
    ],
  },
  {
    key: "ai-tasks",
    label: "结果",
    items: [
      { path: "/cases", icon: "layers", label: "用例管理" },
      { path: "/tasks", icon: "clipboard-list", label: "任务清单" },
      { path: "/reports", icon: "file-bar-chart", label: "测试报告" },
      { path: "/bugs", icon: "bug", label: "BUG单管理" },
    ],
  },
  {
    key: "ops",
    label: "运营",
    requiresOperator: true,
    items: [
      { path: "/ops/model-configs", icon: "model-chip", label: "模型配置" },
      { path: "/ops/users", icon: "users-admin", label: "用户管理" },
    ],
  },
]

export const MOD_COLORS = {
  "/dashboard": "var(--c-dashboard)",
  "/devices": "var(--c-device)",
  "/tasks": "var(--c-task)",
  "/cases": "var(--c-case)",
  "/reports": "var(--c-report)",
  "/bugs": "var(--c-runner)",
  "/ai-assistant": "var(--c-ai)",
  "/serial-log": "var(--c-workflow)",
  "/knowledge-search": "var(--c-case)",
  "/ops/users": "var(--c-account)",
  "/ops/model-configs": "var(--c-ops)",
}
