import { describe, expect, it, beforeEach, vi } from "vitest"
import { fetchDashboardStats } from "@/modules/dashboard/api"
import {
  mapStatsResponse,
  useDashboardStats,
} from "@/modules/dashboard/composables/useDashboardStats"
import type { DashboardRawData } from "@/shared/types/dashboard"

vi.mock("@/modules/dashboard/api", () => ({
  fetchDashboardStats: vi.fn(),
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
      total: 20,
      breakdown: [{ project_id: 1, name: "冒烟项目", total: 8 }],
    },
    assistants: { total: 3 },
    workflows: { total: 2 },
    runs: { active: 2, pending: 1 },

    ai_usage: ZERO_AI_USAGE,
    charts: {

      ai_tokens: { labels: [], total_tokens: [], cache_tokens: [] },
      deepseek_cost: { labels: [], cost: [] },
    },

    recent_activities: [{ type: "success", action: "执行完成", time: "10:00" }],
    last_updated: "2026-08-13 10:00",
    system_status: "no_device",
  }
}

function makeStatsRes(status: boolean, data: DashboardRawData) {
  return { data: { status, data } }
}

describe("[P0] useDashboardStats", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(fetchDashboardStats).mockResolvedValue(makeStatsRes(true, makeRaw()) as never)
  })

  it("loadData 成功：映射全部字段，loading 结束，无 error", async () => {
    const s = useDashboardStats()
    expect(s.loading.value).toBe(true)

    await s.loadData()

    expect(s.loading.value).toBe(false)
    expect(s.error.value).toBeNull()
    expect(s.stats.value.devices).toEqual({ online: 3, total: 5 })
    expect(s.stats.value.cases.breakdown).toHaveLength(1)
    expect(s.stats.value.assistants.total).toBe(3)
    expect(s.stats.value.workflows.total).toBe(2)
    expect(s.stats.value.runs).toEqual({ active: 2, pending: 1 })
    expect(s.stats.value.models.total).toBe(0)
    expect(s.workflowProgress.value).toEqual([])
    expect(s.activities.value).toHaveLength(1)
  })

  it("stats 接口业务失败：写入后端 message", async () => {
    vi.mocked(fetchDashboardStats).mockResolvedValue({
      data: { status: false, message: "服务端统计暂不可用" },
    } as never)

    const s = useDashboardStats()
    await s.loadData()

    expect(s.error.value).toBe("服务端统计暂不可用")
    expect(s.stats.value.devices.total).toBe(0)
  })

  it("stats 请求抛错：写入网络错误文案", async () => {
    vi.mocked(fetchDashboardStats).mockRejectedValue(new Error("boom"))

    const s = useDashboardStats()
    await s.loadData()

    expect(s.error.value).toBe("统计数据加载失败，请检查网络连接")
  })

  it("304：不写任何状态，也不报错", async () => {
    vi.mocked(fetchDashboardStats).mockResolvedValue({
      status: 304,
      headers: { etag: '"abc"' },
      data: "",
    } as never)

    const s = useDashboardStats()
    await s.loadData()

    expect(s.error.value).toBeNull()
    expect(s.stats.value.devices.total).toBe(0)
    expect(s.activities.value).toEqual([])
    expect(s.loading.value).toBe(false)
  })

  it("recent_activities 缺失：activities 保持空数组", async () => {
    const raw = makeRaw()
    delete (raw as { recent_activities?: unknown }).recent_activities
    vi.mocked(fetchDashboardStats).mockResolvedValue(makeStatsRes(true, raw) as never)

    const s = useDashboardStats()
    await s.loadData()

    expect(s.error.value).toBeNull()
    expect(s.activities.value).toEqual([])
  })

  it("响应形状异常（无 data）：整体兜底错误", async () => {
    vi.mocked(fetchDashboardStats).mockResolvedValue(undefined as never)

    const s = useDashboardStats()
    await s.loadData()

    expect(s.error.value).toBe("仪表盘数据加载失败，请稍后重试")
  })

  it("refreshData：置 refreshing，结束后复位并更新数据", async () => {
    let resolveStats!: (v: unknown) => void
    vi.mocked(fetchDashboardStats).mockReturnValue(
      new Promise((r) => {
        resolveStats = r
      }) as never,
    )

    const s = useDashboardStats()
    const p = s.refreshData()
    expect(s.refreshing.value).toBe(true)

    resolveStats(makeStatsRes(true, makeRaw()))
    await p

    expect(s.refreshing.value).toBe(false)
    expect(s.stats.value.devices.online).toBe(3)
  })

  it("refreshSilently：不点亮 loading / refreshing，成功后写数据", async () => {
    const s = useDashboardStats()
    await s.loadData()
    expect(s.loading.value).toBe(false)

    let resolveStats!: (v: unknown) => void
    vi.mocked(fetchDashboardStats).mockReturnValue(
      new Promise((r) => {
        resolveStats = r
      }) as never,
    )

    const p = s.refreshSilently()
    expect(s.loading.value).toBe(false)
    expect(s.refreshing.value).toBe(false)

    resolveStats(makeStatsRes(true, makeRaw()))
    await p

    expect(s.loading.value).toBe(false)
    expect(s.refreshing.value).toBe(false)
    expect(s.stats.value.devices.online).toBe(3)
  })

  it("refreshSilently：仅 workflow_progress 变化时仍写入", async () => {
    const s = useDashboardStats()
    await s.loadData()
    expect(s.workflowProgress.value).toEqual([])

    const next = makeRaw()
    next.charts = {
      ...next.charts,
      workflow_progress: [{ name: "UI执行", done: 5, running: 1 }],
    }
    vi.mocked(fetchDashboardStats).mockResolvedValue(makeStatsRes(true, next) as never)

    await s.refreshSilently()

    expect(s.workflowProgress.value).toEqual([{ name: "UI执行", done: 5, running: 1 }])
    expect(s.stats.value.devices.online).toBe(3)
  })

  it("refreshSilently：失败时保留上次成功数据且不写错误态", async () => {
    const s = useDashboardStats()
    await s.loadData()
    expect(s.stats.value.devices.online).toBe(3)

    vi.mocked(fetchDashboardStats).mockRejectedValue(new Error("boom"))

    await s.refreshSilently()

    expect(s.error.value).toBeNull()
    expect(s.stats.value.devices.online).toBe(3)
  })
})

describe("[P0] mapStatsResponse（纯映射）", () => {
  it("完整数据逐字段映射", () => {
    const mapped = mapStatsResponse(makeRaw())

    expect(mapped.stats.devices).toEqual({ online: 3, total: 5 })
    expect(mapped.stats.cases).toEqual({
      total: 20,
      breakdown: [{ project_id: 1, name: "冒烟项目", total: 8 }],
    })
    expect(mapped.activities).toHaveLength(1)
  })

  it("空对象：全部回退默认值", () => {
    const mapped = mapStatsResponse({} as DashboardRawData)

    expect(mapped.stats.devices).toEqual({ online: 0, total: 0 })
    expect(mapped.stats.cases.breakdown).toEqual([])
    expect(mapped.stats.models.total).toBe(0)
    expect(mapped.aiTokenChart).toEqual({
      labels: [],
      totalTokens: [],
      cacheTokens: [],
      byModel: [],
    })
    expect(mapped.workflowProgress).toEqual([])
    expect(mapped.activities).toEqual([])
  })

  it("workflow_progress 原样透传，缺失回退空数组", () => {
    const withProgress = mapStatsResponse({
      charts: { workflow_progress: [{ name: "UI执行", done: 4, running: 2 }] },
    } as unknown as DashboardRawData)
    const withoutProgress = mapStatsResponse({ charts: {} } as unknown as DashboardRawData)

    expect(withProgress.workflowProgress).toEqual([{ name: "UI执行", done: 4, running: 2 }])
    expect(withoutProgress.workflowProgress).toEqual([])
  })

  it("models 计数来自顶层字段，缺失回退 0", () => {
    expect(
      mapStatsResponse({ models: { total: 7 } } as unknown as DashboardRawData).stats.models.total,
    ).toBe(7)
    expect(mapStatsResponse({} as DashboardRawData).stats.models.total).toBe(0)
  })

  it("ai_tokens / deepseek_cost：snake_case 映射为 camelCase", () => {
    const mapped = mapStatsResponse({
      charts: {
        ai_tokens: {
          labels: ["08/16", "08/17"],
          total_tokens: [1000, 2000],
          cache_tokens: [100, 200],
        },
        deepseek_cost: {
          labels: ["08/16", "08/17"],
          cost: [0.01, 0.02],
        },
      },
    } as DashboardRawData)

    expect(mapped.aiTokenChart).toEqual({
      labels: ["08/16", "08/17"],
      totalTokens: [1000, 2000],
      cacheTokens: [100, 200],
      byModel: [],
    })
  })

  it("币种换算只读 display_fx，不依赖已退役的费用序列", () => {
    const mapped = mapStatsResponse({
      ai_usage: {
        deepseek_cost: { today: 6.7132, total: 6.7132 },
        display_fx: { date: "2026-11-17", usd_cny: "6.7132" },
      },
    } as DashboardRawData)
    const stored = mapped.stats.aiUsage.deepseekCost.total
    const usd = stored / Number(mapped.stats.aiUsage.displayFx.usdCny)

    expect(stored).toBe(6.7132)
    expect(usd).toBeCloseTo(1)
    expect(mapped.stats.aiUsage.deepseekCost.total).toBe(stored)
  })

  it("部分字段缺失：缺失项回退，存在项保留", () => {
    const mapped = mapStatsResponse({
      devices: { online: 2, total: 4 },
      runs: { active: 1 },
    } as unknown as DashboardRawData)

    expect(mapped.stats.devices.online).toBe(2)
    expect(mapped.stats.devices.total).toBe(4)
    expect(mapped.stats.runs).toEqual({ active: 1, pending: 0 })
    expect(mapped.stats.cases).toEqual({
      total: 0,
      breakdown: [],
    })
    expect(mapped.workflowProgress).toEqual([])
  })
})
