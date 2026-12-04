import type { RouteRecordRaw } from "vue-router"

const routes: RouteRecordRaw[] = [
  {
    path: "/reports",
    name: "report-generator",
    component: () => import("@/modules/report-generator/index.vue"),
    meta: { title: "测试报告" },
  },
  {
    path: "/reports/:run/:name",
    name: "report-viewer",
    component: () => import("@/modules/report-generator/viewer/index.vue"),
    meta: { title: "报告详情" },
  },
]

export default routes
