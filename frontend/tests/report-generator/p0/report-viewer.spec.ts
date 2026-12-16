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
    screenshots: 3,
    tokens: { input: 2_951_743, output: 31_979, cache_hit: 2_692_736, total: 2_983_722 },
    by_tool: [["adb_tap", 2]],
  },
  checks: [{ subject: "登录成功", description: "首页出现" }],
  media: { dir: "media" },
  events_digest: { total: 3, by_type: {} },
  parts: { report: true, trace: true, events: true, raw: true },
  case: {
    case_label: "H6810 定时功能测试（UI 验证）",
    task_title: "UI执行",
    orchestration: "sop",
    workflow_kind: "ui_automation",
    device: "R5CT62RH88F",
  },
}

const REPORT = {
  phases: [
    {
      name: "登录",
      count: 2,
      roles: 2,
      model_ms: 5_420_000,
      tool_ms: 1_820_000,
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
      images: [{ key: "shot-2.png", media_type: "image/png" }],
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

const REPORT_WITHOUT_TIME = {
  ...REPORT,
  phases: REPORT.phases.map(({ model_ms: _model, tool_ms: _tool, ...rest }) => rest),
}

function answerWith(report: unknown, meta: unknown = META) {
  return (_run: string, _name: string, part: string) => {
    const payload = part === "meta" ? meta : part === "report" ? report : {}
    return Promise.resolve({ data: { status: true, data: payload } })
  }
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
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(REPORT) as never)
  })

  it("renders header, six cards and the overview panel first", async () => {
    const wrapper = await mountViewer()

    expect(wrapper.find(".brand-title").text()).toBe("H6810 定时功能测试（UI 验证）")
    expect(wrapper.find(".brand-text .control-chip").text()).toBe("SOP")
    expect(wrapper.find(".wb-header").findAll("button")).toHaveLength(0)
    expect(wrapper.find(".rv-bar").find("button").text()).toBe("返回报告列表")
    expect(wrapper.findAll(".kpi-row .kpi-card")).toHaveLength(6)
    expect(wrapper.find(".kpi-row").text()).toContain("PASS")
    expect(wrapper.find(".kpi-row").text()).toContain("词元")
    expect(wrapper.find(".kpi-row").text()).toContain("2.98M")
    expect(wrapper.find("#rv-panel-overview").exists()).toBe(true)
    expect(wrapper.findAll(".rv-phase")).toHaveLength(0)
    expect(wrapper.find(".rv-foot").text()).toContain("共 2 次工具调用")
  })

  it("orders three tabs as overview, shots and report", async () => {
    const wrapper = await mountViewer()

    const tabs = wrapper.findAll(".filter-tab").map((tab) => tab.text())
    expect(tabs).toEqual(["概览", "截图", "报告"])
    expect(wrapper.find(".filter-tab.active").text()).toBe("概览")
  })

  it("shows model and tool time on the phase head", async () => {
    const wrapper = await mountViewer()

    await openTab(wrapper, "报告")
    expect(wrapper.find(".rv-phase__meta").text()).toBe(
      "模型时间 1h30min20s · 工具时间 30min20s · 2 次调用 · 2 个角色",
    )
  })

  it("falls back to call and role counts when phase time is missing", async () => {
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(REPORT_WITHOUT_TIME) as never)
    const wrapper = await mountViewer()

    await openTab(wrapper, "报告")
    expect(wrapper.find(".rv-phase__meta").text()).toBe("2 次调用 · 2 个角色")
  })

  it("hides zero phase time instead of printing 0s", async () => {
    const zeroTime = {
      ...REPORT,
      phases: REPORT.phases.map((phase) => ({ ...phase, model_ms: 0, tool_ms: 0 })),
    }
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(zeroTime) as never)
    const wrapper = await mountViewer()

    await openTab(wrapper, "报告")
    expect(wrapper.find(".rv-phase__meta").text()).toBe("2 次调用 · 2 个角色")
  })

  it("falls back to the raw verdict when ok is missing", async () => {
    const meta = { ...META, meta: { ...META.meta, verdict: "运行中断：设备掉线" } }
    delete (meta.meta as Record<string, unknown>).ok
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(REPORT, meta) as never)
    const wrapper = await mountViewer()

    const cards = wrapper.find(".kpi-row").text()
    expect(cards).toContain("运行中断：设备掉线")
    expect(cards).not.toContain("PASS")
  })

  it("expands phase then role to reveal step cards with duration", async () => {
    const wrapper = await mountViewer()

    await openTab(wrapper, "报告")
    await wrapper.find(".rv-phase__head").trigger("click")
    expect(wrapper.find(".rv-phase__head").attributes("aria-expanded")).toBe("true")
    expect(wrapper.findAll(".rv-role")).toHaveLength(2)

    await wrapper.find(".rv-role__head").trigger("click")
    expect(wrapper.findAll(".rv-card")).toHaveLength(2)
    expect(wrapper.findAll(".rv-card__meta").map((node) => node.text())).toEqual([
      "100 ms",
      "120 ms",
    ])
  })

  it("renders verdict detail and token scale on the overview panel", async () => {
    const wrapper = await mountViewer()

    const overview = wrapper.find("#rv-panel-overview")
    expect(overview.text()).toContain("PASS")
    expect(overview.text()).toContain("通过")
    expect(overview.text()).toContain("输入 2.95M")
    expect(overview.text()).toContain("输出 32.0K")
    expect(overview.text()).toContain("缓存 2.69M")
  })

  it("opens a screenshot frame detail from the shots tab", async () => {
    const wrapper = await mountViewer()

    await openTab(wrapper, "截图")
    const frames = wrapper.findAll(".frame")
    expect(frames).toHaveLength(3)

    await frames[1].trigger("click")
    const dialog = wrapper.find('[role="dialog"]')
    expect(dialog.exists()).toBe(true)
    expect(dialog.text()).toContain("点 (0.5, 0.5)")
    expect(dialog.text()).toContain("点登录按钮")
  })

  it("collapses and expands screenshot groups", async () => {
    const wrapper = await mountViewer()

    await openTab(wrapper, "截图")
    expect(wrapper.findAll(".frame")).toHaveLength(3)
    expect(wrapper.find(".rv-frames__group-head").attributes("aria-expanded")).toBe("true")

    await wrapper.find(".rv-frames__group-head").trigger("click")
    expect(wrapper.find(".rv-frames__group-head").attributes("aria-expanded")).toBe("false")
    expect(wrapper.findAll(".frame")).toHaveLength(0)

    await wrapper.find(".rv-frames__group-head").trigger("click")
    expect(wrapper.findAll(".frame")).toHaveLength(3)
  })
})

const SOP_META = {
  ...META,
  meta: { ...META.meta, ok: false, verdict: "未通过 1 步：保存命名快照" },
  summary: { ...META.summary, failed: 0 },
  checks: [
    {
      subject: "启动应用",
      description: "进入详情页",
      passed: true,
      attempts: 1,
      message: "",
      state: "passed",
    },
    {
      subject: "保存命名快照",
      description: "快照存在列表里",
      passed: false,
      attempts: 3,
      message: "没有交接，什么也没保存",
      state: "failed",
    },
    {
      subject: "删除快照",
      description: "列表里不再出现",
      passed: false,
      attempts: 0,
      message: "",
      state: "unrun",
    },
  ],
}

const SOP_REPORT = {
  phases: [
    { name: "启动应用", count: 2, roles: 2, attempt: 1, passed: true, state: "passed", blocks: [] },
    {
      name: "保存命名快照",
      count: 3,
      roles: 2,
      attempt: 3,
      passed: false,
      state: "failed",
      blocks: [],
    },
    { name: "删除快照", count: 0, roles: 0, attempt: 0, passed: false, state: "unrun", blocks: [] },
  ],
  steps: [],
}

const RETRY_REPORT = {
  phases: [
    {
      name: "保存命名快照",
      count: 2,
      roles: 2,
      attempt: 2,
      passed: true,
      state: "passed",
      blocks: [
        {
          role: "executor",
          label: "执行者",
          agent: "exec",
          attempt: 1,
          items: [{ kind: "text", text: "第 1 次开工" }],
        },
        {
          role: "verifier",
          label: "验收者",
          agent: "verif",
          attempt: 1,
          items: [{ kind: "text", text: "第 1 次驳回" }],
        },
        {
          role: "executor",
          label: "执行者",
          agent: "exec",
          attempt: 2,
          items: [{ kind: "text", text: "第 2 次开工" }],
        },
        {
          role: "verifier",
          label: "验收者",
          agent: "verif",
          attempt: 2,
          items: [{ kind: "text", text: "第 2 次通过" }],
        },
      ],
    },
  ],
  steps: [],
}

describe("[P0] report step verdict and attempts", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it("shows attempt count and verdict on phase heads", async () => {
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(SOP_REPORT, SOP_META) as never)
    const wrapper = await mountViewer()

    await openTab(wrapper, "报告")
    const metas = wrapper.findAll(".rv-phase__meta").map((node) => node.text())
    expect(metas[0]).toContain("通过")
    expect(metas[0]).not.toContain("第 1 次")
    expect(metas[1]).toContain("第 3 次尝试未通过")
    expect(metas[2]).toContain("未执行")
  })

  it("shows the reject message when the failed phase expands", async () => {
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(SOP_REPORT, SOP_META) as never)
    const wrapper = await mountViewer()

    await openTab(wrapper, "报告")
    const heads = wrapper.findAll(".rv-phase__head")
    await heads[1].trigger("click")
    expect(wrapper.findAll(".rv-phase__body")[0].text()).toContain("没有交接，什么也没保存")
  })

  it("matches the reject message when the check subject carries a step suffix", async () => {
    const meta = {
      ...SOP_META,
      checks: SOP_META.checks.map((check, index) =>
        index === 1 ? { ...check, subject: "保存命名快照 · 第 2 步" } : check,
      ),
    }
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(SOP_REPORT, meta) as never)
    const wrapper = await mountViewer()

    await openTab(wrapper, "报告")
    await wrapper.findAll(".rv-phase__head")[1].trigger("click")
    expect(wrapper.find(".rv-phase__body").text()).toContain("没有交接，什么也没保存")
  })

  it("renders a running step as executing", async () => {
    const meta = {
      ...SOP_META,
      meta: { ...SOP_META.meta, ok: false, verdict: "执行中" },
      checks: [
        {
          subject: "启动应用",
          description: "进入详情页",
          passed: false,
          attempts: 1,
          message: "",
          state: "running",
        },
      ],
    }
    const report = {
      ...SOP_REPORT,
      phases: [{ ...SOP_REPORT.phases[0], state: "running" }],
    }
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(report, meta) as never)
    const wrapper = await mountViewer()

    const overview = wrapper.find("#rv-panel-overview").text()
    expect(overview).toContain("执行中")
    expect(overview).not.toContain("未通过")
    expect(wrapper.find("#rv-panel-overview .rv-check__state").classes()).toContain("is-running")
  })

  it("counts failed steps instead of tool failures", async () => {
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(SOP_REPORT, SOP_META) as never)
    const wrapper = await mountViewer()

    const failedCard = wrapper
      .findAll(".kpi-row .kpi-card")
      .find((card) => card.text().includes("失败"))
    expect(failedCard?.text()).toContain("1")
  })

  it("falls back to tool failures when steps carry no verdict", async () => {
    const meta = { ...META, summary: { ...META.summary, failed: 2 } }
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(REPORT, meta) as never)
    const wrapper = await mountViewer()

    const failedCard = wrapper
      .findAll(".kpi-row .kpi-card")
      .find((card) => card.text().includes("失败"))
    expect(failedCard?.text()).toContain("2")
  })

  it("renders check verdicts and attempts on the overview panel", async () => {
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(SOP_REPORT, SOP_META) as never)
    const wrapper = await mountViewer()

    const overview = wrapper.find("#rv-panel-overview").text()
    expect(overview).toContain("第 3 次尝试未通过")
    expect(overview).toContain("未执行")
    expect(overview).toContain("驳回：没有交接，什么也没保存")
  })

  it("colors passed checks green and failed checks red", async () => {
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(SOP_REPORT, SOP_META) as never)
    const wrapper = await mountViewer()

    const states = wrapper.findAll("#rv-panel-overview .rv-check__state")
    expect(states.map((node) => node.text())).toEqual(["· 通过", "· 第 3 次尝试未通过", "· 未执行"])
    expect(states[0].classes()).toContain("is-passed")
    expect(states[1].classes()).toContain("is-failed")
    expect(states[2].classes()).toContain("is-unrun")
  })

  it("splits a retried step into per-attempt blocks", async () => {
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(RETRY_REPORT, SOP_META) as never)
    const wrapper = await mountViewer()

    await openTab(wrapper, "报告")
    await wrapper.find(".rv-phase__head").trigger("click")
    expect(wrapper.findAll(".rv-attempt__head").map((node) => node.text())).toEqual([
      "第 1 次",
      "第 2 次",
    ])
    expect(wrapper.findAll(".rv-role")).toHaveLength(4)
  })

  it("hides attempt heads when the step was never retried", async () => {
    const single = {
      phases: [
        {
          ...RETRY_REPORT.phases[0],
          attempt: 1,
          blocks: RETRY_REPORT.phases[0].blocks
            .slice(0, 2)
            .map((block) => ({ ...block, attempt: 1 })),
        },
      ],
      steps: [],
    }
    vi.mocked(fetchReportDocument).mockImplementation(answerWith(single, SOP_META) as never)
    const wrapper = await mountViewer()

    await openTab(wrapper, "报告")
    await wrapper.find(".rv-phase__head").trigger("click")
    expect(wrapper.findAll(".rv-attempt__head")).toHaveLength(0)
    expect(wrapper.findAll(".rv-role")).toHaveLength(2)
  })
})
