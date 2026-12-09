import type { RouteRecordRaw } from "vue-router"

const routes: RouteRecordRaw[] = [
  {
    path: "/ai-assistant",
    name: "ai-assistant",
    component: () => import("@/modules/ai-assistant/index.vue"),
    meta: { title: "平台助手" },
  },
]

export default routes
