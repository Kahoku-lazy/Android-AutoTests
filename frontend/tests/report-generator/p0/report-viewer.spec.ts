import { flushPromises, mount } from "@vue/test-utils"
import { beforeEach, describe, expect, it, vi } from "vitest"
import ReportViewer from "@/modules/report-generator/viewer/index.vue"

vi.mock("@/modules/report-generator/api", () => ({ fetchReportDocument: vi.fn() }))

vi.mock("@/shared/api-client", () => ({ default: { get: vi.fn() } }))

import { fetchReportDocument } from "@/modules/report-generator/api"

const RUN = "20261203_190000"
const NAME = "20261203_190000_sop_bound.report.json"

const META = {
  schema: "agent-report/1",
  meta: {
    task: "登录并下单",
    title: "",
    verdict: "通过",
    ok: true,
    cost_s: 8.5,
    generated_at: "2026-12-03T19:00:00",
    source: "run",
  },
  summary: {
    cost_s: 8.5,
    tool_calls: 2,
    failed: 0,
    screenshots: 1,
    tokens: { input: 10, output: 5, cache_hit: 3, total: 15 },
    by_tool: [["adb_tap", 2]],
  },
  checks: [{ subject: "登录成功", description: "首页出现" }],
  media: { dir: "media" },
  events_digest: { total: 3, by_type: {} },
  parts: { report: true, trace: true, events: true, raw: true },
}

const REPORT = {
  phases: [
    {
      name: "登录",
      count: 1,
      roles: 1,
      blocks: [
        {
          role: "executor",
          label: "执行者",
          agent: "executor-agent",
          items: [{ kind: "tool", step: 1 }],
        },
      ],
    },
  ],
  steps: [
    {
      index: 1,
      tool: "adb_tap",
      input: '{"x":1}',
      output: "ok",
      note: "点击登录",
      images: [],
      span_ms: 120,
    },
  ],
}

const EVENTS = {
  items: [
    { event: "reply_start", t_ms: 0 },
    { event: "ToolCallEndEvent", t_ms: 12 },
  ],
  cursor: "2",
  limit: 100,
}

const EVENTS_MORE = { items: [{ event: "ToolResultEndEvent", t_ms: 30 }], cursor: "", limit: 100 }

const TRACE = {
  spans: [
    {
      kind: "tool",
      name: "adb_tap",
      round: 1,
      start_ms: 0,
      end_ms: 120,
      state: "success",
      step: 1,
    },
  ],
  steps: REPORT.steps,
}

function answer(part: string) {
  const payload =
    part === "meta"
      ? META
      : part === "report"
        ? REPORT
        : part === "trace"
          ? TRACE
          : part === "events"
            ? EVENTS
            : {}
  return Promise.resolve({ data: { status: true, data: payload } })
}

async function mountViewer() {
  const wrapper = mount(ReportViewer, {
    props: { run: RUN, name: NAME },
    global: { stubs: { OrdinalMark: true, teleport: true } },
  })
  await flushPromises()
  return wrapper
}

describe("[P0] report viewer", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(fetchReportDocument).mockImplementation(((
      _run: string,
      _name: string,
      part: string,
    ) => answer(part)) as never)
  })

  it("renders header, summary and folded phases", async () => {
    const wrapper = await mountViewer()

    expect(wrapper.text()).toContain("登录并下单")
    expect(wrapper.text()).toContain("通过")
    expect(wrapper.findAll(".filter-tab")).toHaveLength(6)
    expect(wrapper.findAll(".rv-phase")).toHaveLength(1)
    expect(wrapper.findAll(".rv-role")).toHaveLength(0)
  })

  it("expands all levels with the toolbar button", async () => {
    const wrapper = await mountViewer()

    const expand = wrapper.findAll("button").find((button) => button.text() === "展开全部")
    await expand!.trigger("click")
    expect(wrapper.find(".rv-phase__head").attributes("aria-expanded")).toBe("true")
    expect(wrapper.find(".rv-role__head").attributes("aria-expanded")).toBe("true")
    expect(wrapper.find(".rv-card__head").attributes("aria-expanded")).toBe("true")

    const collapse = wrapper.findAll("button").find((button) => button.text() === "收起全部")
    await collapse!.trigger("click")
    expect(wrapper.find(".rv-phase__head").attributes("aria-expanded")).toBe("false")
  })

  it("renders sop stage cards", async () => {
    const wrapper = await mountViewer()

    const stageTab = wrapper.findAll(".filter-tab").find((tab) => tab.text() === "阶段")
    await stageTab!.trigger("click")
    await flushPromises()
    expect(wrapper.findAll(".rv-stage__card")).toHaveLength(1)
    expect(wrapper.find(".rv-verdict").text()).toBe("通过")
  })

  it("filters events by kind", async () => {
    const wrapper = await mountViewer()
    const eventsTab = wrapper.findAll(".filter-tab").find((tab) => tab.text() === "事件流")
    await eventsTab!.trigger("click")
    await flushPromises()

    const modelChip = wrapper.findAll(".rv-chip").find((chip) => chip.text() === "模型")
    await modelChip!.trigger("click")
    expect(wrapper.findAll(".rv-event")).toHaveLength(0)
    expect(wrapper.text()).toContain("本轮没有可展示的事件")
  })

  it("pages events through the cursor", async () => {
    const wrapper = await mountViewer()
    vi.mocked(fetchReportDocument).mockImplementation(((
      _run: string,
      _name: string,
      part: string,
      params: { cursor?: string } = {},
    ) =>
      Promise.resolve({
        data: { status: true, data: params.cursor ? EVENTS_MORE : EVENTS },
      })) as never)

    const eventsTab = wrapper.findAll(".filter-tab").find((tab) => tab.text() === "事件流")
    await eventsTab!.trigger("click")
    await flushPromises()
    expect(wrapper.findAll(".rv-event")).toHaveLength(2)

    const more = wrapper.findAll("button").find((button) => button.text().includes("加载更多"))
    await more!.trigger("click")
    await flushPromises()
    expect(wrapper.findAll(".rv-event")).toHaveLength(3)
  })

  it("opens the call drawer with three tabs", async () => {
    const wrapper = await mountViewer()

    const traceTab = wrapper.findAll(".filter-tab").find((tab) => tab.text() === "轨迹")!
    await traceTab.trigger("click")
    await flushPromises()
    expect(wrapper.find(".rv-timeline__bar")).toBeTruthy()

    await wrapper.find(".rv-call__head").trigger("click")
    expect(wrapper.find(".rv-drawer").exists()).toBe(true)
    expect(wrapper.findAll(".rv-drawer__tab")).toHaveLength(3)

    await wrapper.findAll(".rv-drawer__tab")[1].trigger("click")
    expect(wrapper.find(".rv-drawer__pre").text()).toContain('"x":1')

    await wrapper.find(".rv-drawer__close").trigger("click")
    expect(wrapper.find(".rv-drawer").exists()).toBe(false)
  })
})
