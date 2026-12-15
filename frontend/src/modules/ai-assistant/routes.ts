import type { RouteRecordRaw } from "vue-router"

const routes: RouteRecordRaw[] = [
  {
    path: "/ai-assistant",
    name: "ai-assistant",
    component: () => import("@/modules/ai-assistant/index.vue"),
    meta: { title: "平台助手" },
  },
  {
    path: "/ai-assistant/assistants/new",
    name: "ai-assistant-create",
    component: () => import("@/modules/ai-assistant/AssistantConfigPage.vue"),
    meta: { title: "配置助手" },
  },
  {
    path: "/ai-assistant/assistants/:assistantId",
    name: "ai-assistant-config",
    component: () => import("@/modules/ai-assistant/AssistantConfigPage.vue"),
    meta: { title: "配置助手" },
  },
]

export default routes
