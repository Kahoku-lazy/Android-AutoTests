import { describe, expect, it } from "vitest"

const SOURCES = import.meta.glob("../../../src/modules/dashboard/**/*.{vue,css}", {
  query: "?raw",
  import: "default",
  eager: true,
}) as Record<string, string>

function readSource(suffix: string): string {
  const key = Object.keys(SOURCES).find((path) => path.endsWith(suffix))
  if (!key) throw new Error(`missing source: ${suffix}`)
  return SOURCES[key]
}

describe("[P1] 仪表盘不保留已退役数据链的 UI", () => {
  it("页面与样式里没有 Voice 切换与智能体用量卡", () => {
    const page = readSource("dashboard/index.vue")
    const style = readSource("dashboard/DashboardView.style.css")

    expect(page).not.toContain("trendScope")
    expect(page).not.toContain("agent-usage")
    expect(page).not.toMatch(/\bVoice\b/)
    expect(style).not.toContain("trend-scope")
  })

  it("任务结果面板不再渲染后端不返回的逐用例字段", () => {
    const panel = readSource("dashboard/components/TaskResultPanel.vue")

    expect(panel).not.toContain("task.cases")
    expect(panel).not.toContain("task.total")
    expect(panel).not.toContain("case-icon")
  })

  it("活动时间线不再暴露无人使用的句柄与 agent 分支样式", () => {
    const timeline = readSource("dashboard/components/ActivityTimeline.vue")

    expect(timeline).not.toContain("defineExpose")
    expect(timeline).not.toContain("timeline-item--agent")
  })
})
