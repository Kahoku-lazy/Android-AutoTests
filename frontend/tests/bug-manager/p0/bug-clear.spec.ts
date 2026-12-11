import { flushPromises, mount } from "@vue/test-utils"
import { beforeEach, describe, expect, it, vi } from "vitest"

const confirmMock = vi.hoisted(() => ({ confirmDecision: vi.fn() }))
const routerMock = vi.hoisted(() => ({ push: vi.fn() }))

vi.mock("@/shared/components/patterns/confirm", () => confirmMock)
vi.mock("vue-router", () => ({ useRouter: () => routerMock, useRoute: () => ({ params: {} }) }))
vi.mock("@/modules/bug-manager/api", () => ({
  listBugs: vi.fn(),
  syncBugs: vi.fn(),
  clearBugs: vi.fn(),
  batchUpdateBugStatus: vi.fn(),
  getBug: vi.fn(),
  updateBugStatus: vi.fn(),
}))

import BugWorkbench from "@/modules/bug-manager/index.vue"
import { clearBugs, listBugs } from "@/modules/bug-manager/api"

const STUBS = {
  WorkbenchHeader: true,
  ControlChip: true,
  ControlPager: true,
  ControlSeg: true,
  ControlSearch: true,
  ControlSelect: true,
  KpiCard: true,
  AppTable: true,
  AppTooltip: true,
  EmptyState: true,
  ErrorState: true,
  BugDetailDrawer: true,
  BugDistributionChart: true,
  BugIdentityCell: true,
}

const BUG = {
  id: 1,
  bug_no: "BUG-0001",
  category: "ui_automation",
  title: "图片页未完成",
  task_id: 341,
  task_title: "H6810 全功能测试",
  created_by_name: "admin",
  created_at: "2026-12-11T16:38:00",
  status: "open",
  status_label: "待处理",
}

function listPayload(items: unknown[]) {
  const summary = {
    total: items.length,
    ui_automation: items.length,
    case_authoring: 0,
    requirement_breakdown: 0,
    open: items.length,
    resolved: 0,
    ignored: 0,
  }
  return {
    data: {
      status: true,
      data: { summary, distribution: summary, owners: [], total: items.length, items },
    },
  }
}

function buttonWithText(wrapper: ReturnType<typeof mount>, text: string) {
  const button = wrapper.findAll("button").find((node) => node.text().includes(text))
  if (!button) throw new Error(`找不到按钮：${text}`)
  return button
}

async function mountWorkbench() {
  const wrapper = mount(BugWorkbench, { global: { stubs: STUBS } })
  await flushPromises()
  return wrapper
}

describe("[P0] bug ledger debug clear", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(clearBugs).mockResolvedValue({ data: { status: true, data: { deleted: 1 } } })
    confirmMock.confirmDecision.mockResolvedValue(true)
  })

  it("clears all bugs after confirmation and reloads the ledger", async () => {
    vi.mocked(listBugs)
      .mockResolvedValueOnce(listPayload([BUG]) as never)
      .mockResolvedValue(listPayload([]) as never)

    const wrapper = await mountWorkbench()
    const clear = buttonWithText(wrapper, "调试 · 清空")
    expect(clear.attributes("disabled")).toBeUndefined()

    await clear.trigger("click")
    await flushPromises()

    expect(confirmMock.confirmDecision).toHaveBeenCalledTimes(1)
    expect(vi.mocked(clearBugs)).toHaveBeenCalledTimes(1)
    expect(vi.mocked(listBugs)).toHaveBeenCalledTimes(2)
    expect(buttonWithText(wrapper, "调试 · 清空").attributes("disabled")).toBeDefined()

    wrapper.unmount()
  })

  it("keeps the button disabled when the ledger is empty", async () => {
    vi.mocked(listBugs).mockResolvedValue(listPayload([]) as never)

    const wrapper = await mountWorkbench()

    expect(buttonWithText(wrapper, "调试 · 清空").attributes("disabled")).toBeDefined()

    wrapper.unmount()
  })

  it("skips the request when the confirmation is cancelled", async () => {
    confirmMock.confirmDecision.mockResolvedValue(false)
    vi.mocked(listBugs).mockResolvedValue(listPayload([BUG]) as never)

    const wrapper = await mountWorkbench()
    await buttonWithText(wrapper, "调试 · 清空").trigger("click")
    await flushPromises()

    expect(vi.mocked(clearBugs)).not.toHaveBeenCalled()
    expect(vi.mocked(listBugs)).toHaveBeenCalledTimes(1)

    wrapper.unmount()
  })
})
