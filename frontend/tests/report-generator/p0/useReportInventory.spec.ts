import { beforeEach, describe, expect, it, vi } from "vitest"
import { flushPromises } from "@vue/test-utils"
import * as reportApi from "@/modules/report-generator/api"
import { useReportInventory } from "@/modules/report-generator/composables/useReportInventory"
import { mountComposable } from "../../helpers/mountComposable"
import type { ReportListData, ReportRow } from "@/modules/report-generator/types"

vi.mock("@/modules/report-generator/api", () => ({
  listReports: vi.fn(),
  deleteReports: vi.fn(),
  clearReports: vi.fn(),
}))

function payload(overrides: Partial<ReportListData> = {}): {
  data: { status: boolean; data: ReportListData }
} {
  return {
    data: {
      status: true,
      data: {
        summary: { total_reports: 5, sop_reports: 3, agent_reports: 2 },
        total: 5,
        items: [],
        ...overrides,
      },
    },
  }
}

function sopRow(): ReportRow {
  return {
    source: "sop",
    report_run: "20261203_190000",
    report_name: "20261203_190000_sop_bound.report.json",
    view_kind: "document",
    task_id: 7,
    task_title: "登录并下单",
    case_label: "登录",
    device: "R5CT62RH88F",
    status: "completed",
    started_at: "2026-12-03T19:00:00",
    finished_at: "2026-12-03T19:05:00",
    duration: "5m",
  }
}

describe("[P0] useReportInventory", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it("load maps summary / total / items and tabs count reports", async () => {
    vi.mocked(reportApi.listReports).mockResolvedValue(payload())

    const { result, wrapper } = await mountComposable(() => useReportInventory())
    await flushPromises()

    expect(result.summary.value.total_reports).toBe(5)
    expect(result.total.value).toBe(5)
    expect(result.sourceTabs.value.map((tab) => tab.count)).toEqual([5, 3, 2])
    expect(result.error.value).toBe("")

    wrapper.unmount()
  })

  it("source filter is sent to the server and resets page", async () => {
    vi.mocked(reportApi.listReports).mockResolvedValue(payload())

    const { result, wrapper } = await mountComposable(() => useReportInventory())
    await flushPromises()

    result.source.value = "agent"
    await flushPromises()

    const calls = vi.mocked(reportApi.listReports).mock.calls
    const lastCall = calls[calls.length - 1]
    expect(lastCall?.[0]).toMatchObject({ source: "agent" })
    expect(result.currentPage.value).toBe(1)

    wrapper.unmount()
  })

  it("empty payload keeps zero counts and no error", async () => {
    vi.mocked(reportApi.listReports).mockResolvedValue(
      payload({ summary: { total_reports: 0, sop_reports: 0, agent_reports: 0 }, total: 0 }),
    )

    const { result, wrapper } = await mountComposable(() => useReportInventory())
    await flushPromises()

    expect(result.items.value).toEqual([])
    expect(result.sourceTabs.value.map((tab) => tab.count)).toEqual([0, 0, 0])
    expect(result.error.value).toBe("")

    wrapper.unmount()
  })

  it("failed load surfaces error for retry", async () => {
    vi.mocked(reportApi.listReports).mockRejectedValue(new Error("网络错误"))

    const { result, wrapper } = await mountComposable(() => useReportInventory())
    await flushPromises()

    expect(result.error.value).toBe("网络错误")
    expect(result.loading.value).toBe(false)

    wrapper.unmount()
  })

  it("removeSelected posts locators and reloads the ledger", async () => {
    vi.mocked(reportApi.listReports).mockResolvedValue(payload())
    vi.mocked(reportApi.deleteReports).mockResolvedValue({
      data: { status: true, data: { deleted: 1, failed: 0 } },
    })

    const { result, wrapper } = await mountComposable(() => useReportInventory())
    await flushPromises()

    const outcome = await result.removeSelected([sopRow()])

    expect(outcome).toEqual({ deleted: 1, failed: 0 })
    expect(vi.mocked(reportApi.deleteReports)).toHaveBeenCalledWith([
      {
        source: "sop",
        run: "20261203_190000",
        name: "20261203_190000_sop_bound.report.json",
        task_id: 7,
      },
    ])
    expect(vi.mocked(reportApi.listReports)).toHaveBeenCalledTimes(2)

    wrapper.unmount()
  })

  it("removeSelected keeps rows when the server rejects", async () => {
    vi.mocked(reportApi.listReports).mockResolvedValue(payload())
    vi.mocked(reportApi.deleteReports).mockResolvedValue({
      data: { status: false, message: "失败", data: undefined as never },
    })

    const { result, wrapper } = await mountComposable(() => useReportInventory())
    await flushPromises()

    const outcome = await result.removeSelected([sopRow()])

    expect(outcome).toBeNull()
    expect(vi.mocked(reportApi.listReports)).toHaveBeenCalledTimes(1)

    wrapper.unmount()
  })

  it("clearAll posts the clear endpoint and reloads", async () => {
    vi.mocked(reportApi.listReports).mockResolvedValue(payload())
    vi.mocked(reportApi.clearReports).mockResolvedValue({
      data: { status: true, data: { deleted: 5, failed: 0 } },
    })

    const { result, wrapper } = await mountComposable(() => useReportInventory())
    await flushPromises()

    const outcome = await result.clearAll()

    expect(outcome).toEqual({ deleted: 5, failed: 0 })
    expect(vi.mocked(reportApi.clearReports)).toHaveBeenCalledTimes(1)
    expect(vi.mocked(reportApi.listReports)).toHaveBeenCalledTimes(2)

    wrapper.unmount()
  })
})
