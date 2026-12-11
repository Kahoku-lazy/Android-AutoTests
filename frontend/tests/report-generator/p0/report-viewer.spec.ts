import { flushPromises, mount } from "@vue/test-utils"
import { beforeEach, describe, expect, it, vi } from "vitest"
import ReportViewer from "@/modules/report-generator/viewer/index.vue"

const routerMock = vi.hoisted(() => ({
  push: vi.fn(),
  route: { params: { run: "20261203_190000", name: "20261203_190000_sop_bound.report.json" } },
}))

vi.mock("vue-router", () => ({
  useRoute: () => routerMock.route,
  useRouter: () => ({ push: routerMock.push }),
}))

vi.mock("@/modules/report-generator/api", () => ({ fetchReportDocument: vi.fn() }))

vi.mock("@/shared/api-client", () => ({ default: { get: vi.fn() } }))

import { fetchReportDocument } from "@/modules/report-generator/api"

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
      count: 2,
      roles: 2,
      blocks: [
        {
          role: "executor",
          label: "执行者",
          agent: "executor-agent",
          items: [
            { kind: "text", text: "先截图确认当前页面。" },
            { kind: "tool", step: 1 },
            { kind: "thinking", text: "页面已打开，点登录按钮。" },
            { kind: "tool", step: 2 },
          ],
        },
        {
          role: "verifier",
          label: "验收者",
          agent: "verifier-agent",
          items: [
            { kind: "thinking", text: "需要确认首页出现。" },
            { kind: "tool", step: 3 },
            { kind: "tool", step: 4 },
          ],
        },
      ],
    },
  ],
  steps: [
    {
      index: 1,
      tool: "adb_screenshot",
      input: '{"serial":"R5CT62RH88F"}',
      output: "ok",
      note: "",
      images: [{ key: "shot-1.png", media_type: "image/png" }],
      span_ms: 100,
    },
    {
      index: 2,
      tool: "adb_tap",
      input: '{"nx":0.5,"ny":0.5}',
      output: "ok",
      note: "",
      images: [],
      span_ms: 120,
    },
    {
      index: 3,
      tool: "adb_screenshot",
      input: '{"serial":"R5CT62RH88F"}',
      output: "ok",
      note: "",
      images: [{ key: "shot-3.png", media_type: "image/png" }],
      span_ms: 90,
    },
    {
      index: 4,
      tool: "GenerateStructuredOutput",
      input: '{"passed":true,"message":"截图确认：首页已出现"}',
      output: "ok",
      note: "",
      images: [],
      span_ms: 50,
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

function answer(part: string) {
  const payload =
    part === "meta" ? META : part === "report" ? REPORT : part === "events" ? EVENTS : {}
  return Promise.resolve({ data: { status: true, data: payload } })
}

async function mountViewer() {
  const wrapper = mount(ReportViewer, { global: { stubs: { OrdinalMark: true } } })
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

  it("renders header, summary and the first phase frames", async () => {
    const wrapper = await mountViewer()

    expect(wrapper.text()).toContain("登录并下单")
    expect(wrapper.text()).toContain("通过")
    expect(wrapper.findAll(".rv-frames__phase")).toHaveLength(1)
    expect(wrapper.findAll(".frame")).toHaveLength(1)
    expect(wrapper.text()).toContain("点 (0.5, 0.5)")
  })

  it("marks the tap position and can hide marks", async () => {
    const wrapper = await mountViewer()

    expect(wrapper.findAll(".frame__dot")).toHaveLength(1)
    await wrapper.find(".rv-frames__toggle").trigger("click")
    expect(wrapper.findAll(".frame__dot")).toHaveLength(0)
  })

  it("switches to verifier frames with the assertion text", async () => {
    const wrapper = await mountViewer()

    const verify = wrapper.findAll(".rv-frames__role")[1]
    await verify.trigger("click")
    expect(wrapper.findAll(".frame.is-verify")).toHaveLength(1)
    expect(wrapper.text()).toContain("首页已出现")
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
})
