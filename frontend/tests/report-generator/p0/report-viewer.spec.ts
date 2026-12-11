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

async function openTab(wrapper: ReturnType<typeof mount>, label: string) {
  const tab = wrapper.findAll(".filter-tab").find((item) => item.text() === label)
  await tab!.trigger("click")
  await flushPromises()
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

  it("renders header and the folded report tree", async () => {
    const wrapper = await mountViewer()

    expect(wrapper.text()).toContain("登录并下单")
    expect(wrapper.text()).toContain("通过")
    expect(wrapper.findAll(".rv-phase")).toHaveLength(1)
    expect(wrapper.findAll(".rv-role")).toHaveLength(0)
  })

  it("expands phase then role to reveal step cards", async () => {
    const wrapper = await mountViewer()

    await wrapper.find(".rv-phase__head").trigger("click")
    expect(wrapper.find(".rv-phase__head").attributes("aria-expanded")).toBe("true")
    expect(wrapper.findAll(".rv-role")).toHaveLength(2)

    await wrapper.find(".rv-role__head").trigger("click")
    expect(wrapper.findAll(".rv-card")).toHaveLength(2)
  })

  it("shows call and role counts on the phase head and drops the stage tab", async () => {
    const wrapper = await mountViewer()

    const tabs = wrapper.findAll(".filter-tab").map((tab) => tab.text())
    expect(tabs).toEqual(["报告", "截图", "概览", "事件流", "原始记录"])
    expect(wrapper.find(".rv-phase__meta").text()).toBe("2 次调用 · 2 个角色")
  })

  it("opens a screenshot frame detail from the shots tab", async () => {
    const wrapper = await mountViewer()

    await openTab(wrapper, "截图")
    expect(wrapper.findAll(".frame")).toHaveLength(1)

    await wrapper.find(".frame").trigger("click")
    const dialog = wrapper.find('[role="dialog"]')
    expect(dialog.exists()).toBe(true)
    expect(dialog.text()).toContain("点 (0.5, 0.5)")
    expect(dialog.text()).toContain("点登录按钮")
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

    await openTab(wrapper, "事件流")
    expect(wrapper.findAll(".rv-event")).toHaveLength(2)

    const more = wrapper.findAll("button").find((button) => button.text().includes("加载更多"))
    await more!.trigger("click")
    await flushPromises()
    expect(wrapper.findAll(".rv-event")).toHaveLength(3)
  })
})
