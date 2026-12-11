import { defineComponent, nextTick } from "vue"
import { flushPromises, mount } from "@vue/test-utils"
import { beforeEach, describe, expect, it, vi } from "vitest"

const confirmMock = vi.hoisted(() => ({ confirmDecision: vi.fn() }))

vi.mock("@/shared/components/patterns/confirm", () => confirmMock)
vi.mock("@/modules/report-generator/api", () => ({
  listReports: vi.fn(),
  deleteReports: vi.fn(),
  clearReports: vi.fn(),
}))
vi.mock("@/modules/task-list/api/tasks", () => ({ fetchTaskReport: vi.fn() }))
vi.mock("@/modules/ai-assistant/api/assistants", () => ({
  issueLogTicket: vi.fn(),
  threadLogUrl: vi.fn(),
}))

import ReportList from "@/modules/report-generator/index.vue"
import { clearReports, deleteReports, listReports } from "@/modules/report-generator/api"

const ROW = {
  source: "sop" as const,
  report_run: "20261203_190000",
  report_name: "20261203_190000_sop_bound.report.json",
  view_kind: "document" as const,
  task_id: 7,
  task_title: "登录并下单",
  case_label: "登录",
  device: "R5CT62RH88F",
  status: "completed",
  started_at: "2026-12-03T19:00:00",
  finished_at: "2026-12-03T19:05:00",
  duration: "5m",
}

const AppTableStub = defineComponent({
  name: "AppTable",
  props: ["columns", "dataSource"],
  emits: ["selection-change"],
  template: "<div class='app-table-stub' />",
})

const STUBS = {
  AppTable: AppTableStub,
  WorkbenchHeader: true,
  FilterTabs: true,
  ControlPager: true,
  ControlSeg: true,
  ControlSearch: true,
  KpiCard: true,
  SectionTag: true,
  EmptyState: true,
  ErrorState: true,
}

function payload(items: unknown[] = [ROW]) {
  return {
    data: {
      status: true,
      data: {
        summary: { total_reports: items.length, sop_reports: items.length, agent_reports: 0 },
        total: items.length,
        items,
      },
    },
  }
}

function buttonWithText(wrapper: ReturnType<typeof mount>, text: string) {
  const button = wrapper.findAll("button").find((node) => node.text().includes(text))
  if (!button) throw new Error(`找不到按钮：${text}`)
  return button
}

async function mountList() {
  const wrapper = mount(ReportList, { global: { stubs: STUBS } })
  await flushPromises()
  return wrapper
}

describe("[P0] report ledger actions", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(listReports).mockResolvedValue(payload() as never)
    vi.mocked(deleteReports).mockResolvedValue({
      data: { status: true, data: { deleted: 1, failed: 0 } },
    } as never)
    vi.mocked(clearReports).mockResolvedValue({
      data: { status: true, data: { deleted: 1, failed: 0 } },
    } as never)
    confirmMock.confirmDecision.mockResolvedValue(true)
  })

  it("renders delete-selected and debug clear with disabled states", async () => {
    const wrapper = await mountList()

    expect(buttonWithText(wrapper, "删除所选（0）").attributes("disabled")).toBeDefined()
    expect(buttonWithText(wrapper, "调试 · 清空").attributes("disabled")).toBeUndefined()

    wrapper.unmount()
  })

  it("enables delete-selected after selection and deletes the picked rows", async () => {
    const wrapper = await mountList()

    wrapper.findComponent(AppTableStub).vm.$emit("selection-change", [ROW])
    await nextTick()

    const remove = buttonWithText(wrapper, "删除所选（1）")
    expect(remove.attributes("disabled")).toBeUndefined()

    await remove.trigger("click")
    await flushPromises()

    expect(confirmMock.confirmDecision).toHaveBeenCalledTimes(1)
    expect(vi.mocked(deleteReports)).toHaveBeenCalledWith([
      {
        source: "sop",
        run: "20261203_190000",
        name: "20261203_190000_sop_bound.report.json",
        task_id: 7,
      },
    ])
    expect(vi.mocked(listReports)).toHaveBeenCalledTimes(2)

    wrapper.unmount()
  })

  it("skips the request when the confirmation is cancelled", async () => {
    confirmMock.confirmDecision.mockResolvedValue(false)
    const wrapper = await mountList()

    wrapper.findComponent(AppTableStub).vm.$emit("selection-change", [ROW])
    await nextTick()
    await buttonWithText(wrapper, "删除所选（1）").trigger("click")
    await flushPromises()

    expect(vi.mocked(deleteReports)).not.toHaveBeenCalled()
    expect(vi.mocked(listReports)).toHaveBeenCalledTimes(1)

    wrapper.unmount()
  })

  it("clears the ledger with a confirmation and disables clear when empty", async () => {
    const wrapper = await mountList()

    await buttonWithText(wrapper, "调试 · 清空").trigger("click")
    await flushPromises()
    expect(vi.mocked(clearReports)).toHaveBeenCalledTimes(1)

    vi.mocked(listReports).mockResolvedValue(payload([]) as never)
    wrapper.unmount()

    const empty = await mountList()
    expect(buttonWithText(empty, "调试 · 清空").attributes("disabled")).toBeDefined()
    empty.unmount()
  })
})
