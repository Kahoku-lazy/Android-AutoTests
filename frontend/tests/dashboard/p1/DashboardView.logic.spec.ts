import { beforeEach, describe, expect, it, vi } from "vitest"
import { flushPromises } from "@vue/test-utils"
import { fetchDashboardStats, fetchRecentActivities } from "@/modules/dashboard/api"
import { useDashboardView } from "@/modules/dashboard/DashboardView.logic"
import { mountComposable } from "../../helpers/mountComposable"
import type { DashboardRawData } from "@/shared/types/dashboard"

vi.mock("@/modules/dashboard/api", () => ({
  fetchDashboardStats: vi.fn(),
  fetchRecentActivities: vi.fn(),
}))

const ZERO_METRIC = { today: 0, total: 0 }
const ZERO_AI_USAGE: DashboardRawData["ai_usage"] = {
  task_count: ZERO_METRIC,
  input_tokens: ZERO_METRIC,
  output_tokens: ZERO_METRIC,
  total_tokens: ZERO_METRIC,
  cache_hit_tokens: ZERO_METRIC,
  cache_hit_rate: ZERO_METRIC,
  avg_tokens_per_task: ZERO_METRIC,
  deepseek_cost: ZERO_METRIC,
}

function makeRaw(): DashboardRawData {
  return {
    devices: { online: 3, total: 5 },
    cases: {
      total: 12,
      breakdown: [
        { project_id: 10, name: "家电冒烟", total: 8 },
        { project_id: 11, name: "空项目", total: 0 },
      ],
    },
    assistants: { total: 3 },
    workflows: { total: 1 },
    runs: { active: 2, pending: 1 },
    ai_usage: ZERO_AI_USAGE,
    charts: {

      ai_tokens: { labels: [], total_tokens: [], cache_tokens: [] },
      deepseek_cost: { labels: [], cost: [] },

    },

    last_updated: "",
    system_status: "normal",
  }
}

async function mountView(raw: DashboardRawData = makeRaw()) {
  vi.mocked(fetchDashboardStats).mockResolvedValue({
    data: { status: true, data: raw },
  } as never)
  vi.mocked(fetchRecentActivities).mockResolvedValue({
    data: { status: true, data: [] },
  } as never)

  const { result } = await mountComposable(() => useDashboardView())
  await flushPromises()
  return result
}

describe("[P1] useDashboardView（编排）", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it("挂载时：自动 loadData，数据进入 stats", async () => {
    const result = await mountView()

    expect(fetchDashboardStats).toHaveBeenCalledTimes(1)
    expect(result.stats.value.devices.online).toBe(3)
    expect(result.loading.value).toBe(false)
  })

  it("caseProjectCards：按项目映射名称、计数与工作台路径", async () => {
    const result = await mountView()

    expect(result.caseProjectCards.value).toEqual([
      {
        name: "家电冒烟",
        total: 8,
        path: "/cases/projects/10",
      },
      {
        name: "空项目",
        total: 0,
        path: "/cases/projects/11",
      },
    ])
    expect(result.stats.value.cases.breakdown).toHaveLength(2)
  })

  it("无项目时 caseProjectCards 为空", async () => {
    const raw = makeRaw()
    raw.cases = { total: 0, breakdown: [] }
    const result = await mountView(raw)

    expect(result.caseProjectCards.value).toEqual([])
  })

  it("暴露展示配置：页头", async () => {
    const result = await mountView()
    expect(result.PAGE_HEADER.title).toBe("仪表盘")
  })
})
