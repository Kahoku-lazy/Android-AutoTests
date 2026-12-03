import { beforeEach, describe, expect, it, vi } from "vitest"
import { defineComponent, ref } from "vue"
import { createRouter, createMemoryHistory } from "vue-router"
import { mount } from "@vue/test-utils"
import DashboardView from "@/modules/dashboard/index.vue"

const operator = ref(false)
const caseCards = ref<{ name: string; total: number; path: string }[]>([])

vi.mock("@/shared/composables/useAuthUser", () => ({
  useAuthUser: () => ({ isOperator: operator }),
}))

vi.mock("@/modules/dashboard/DashboardView.logic", () => ({
  PAGE_HEADER: { title: "仪表盘", icon: "layout-dashboard", iconGradient: "" },
  useDashboardView: () => ({
    loading: ref(false),
    error: ref(null),
    PAGE_HEADER: { title: "仪表盘", icon: "layout-dashboard", iconGradient: "" },
    stats: ref({
      devices: { online: 2, total: 2 },
      cases: { total: 0, breakdown: [] },
      assistants: { total: 3 },
      workflows: { total: 1 },
      runs: { active: 1, pending: 0 },
      models: { total: 5 },

      aiUsage: {
        taskCount: { today: 2, total: 9 },
        inputTokens: { today: 0, total: 0 },
        outputTokens: { today: 0, total: 0 },
        cacheHitRate: { today: 0, total: 0 },
        totalTokens: { today: 0, total: 0 },
        deepseekCost: { today: 0, total: 0 },
        displayFx: { date: "2026-11-17", usdCny: "6.7132" },
      },
    }),
    aiTokenChart: ref({
      labels: [],
      totalTokens: [],
      cacheTokens: [],
      byModel: [],
    }),
    workflowProgress: ref([]),
    activities: ref([]),
    caseProjectCards: caseCards,
    loadData: vi.fn(),
    refreshData: vi.fn(),
  }),
}))

vi.mock("@/modules/dashboard/composables/useMidnightRefresh", () => ({
  useMidnightRefresh: () => undefined,
}))

const Stub = defineComponent({ template: "<div><slot /></div>" })

function mountDashboard() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [{ path: "/:pathMatch(.*)*", component: Stub }],
  })
  return mount(DashboardView, {
    global: {
      plugins: [router],
      stubs: {
        WorkbenchHeader: Stub,
        ErrorState: Stub,
        ModelLineChart: Stub,
        CategoryBarChart: Stub,
        ActivityTimeline: Stub,
        OrdinalMark: Stub,
      },
    },
  })
}

describe("[P0] 平台概览卡片", () => {
  beforeEach(() => {
    operator.value = false
  })

  it("五张运行卡按序展示且不含任务数量", () => {
    const wrapper = mountDashboard()
    const text = wrapper.text()
    const labels = ["在线设备", "平台助手", "平台工作流", "运行中任务", "模型配置"]
    const positions = labels.map((label) => text.indexOf(label))

    expect(positions.every((position) => position >= 0)).toBe(true)
    expect([...positions].sort((a, b) => a - b)).toEqual(positions)

    const statsText = wrapper.find(".board__stats").text()
    expect(statsText).not.toContain("任务数量")
    expect(statsText).not.toContain("活跃智能体")
  })

  it("页面不再渲染运营配置子组与底部状态条", () => {
    operator.value = true
    const text = mountDashboard().text()

    expect(text).not.toContain("运营配置")
    expect(text).not.toContain("用户管理")
    expect(text).not.toContain("最近更新")
    expect(text).not.toContain("无设备连接")
    expect(text).not.toContain("正常运行")
  })

  it("模型配置卡：运营可点，普通用户只读", () => {
    operator.value = false
    const asViewer = mountDashboard().findAll('[role="button"]')

    operator.value = true
    const asOperator = mountDashboard().findAll('[role="button"]')

    expect(asViewer).toHaveLength(4)
    expect(asOperator).toHaveLength(5)
  })

  it("用例项目图下有可聚焦链接，空态给出用例库入口", () => {
    caseCards.value = [{ name: "家电冒烟", total: 8, path: "/cases/projects/10" }]
    const filled = mountDashboard()
    const links = filled.findAll(".case-links a")

    expect(links).toHaveLength(1)
    expect(links[0].attributes("href")).toBe("/cases/projects/10")
    expect(links[0].text()).toBe("家电冒烟")

    caseCards.value = []
    const empty = mountDashboard()

    expect(empty.find(".case-links").exists()).toBe(false)
    expect(empty.text()).toContain("前往用例库")
  })
})
