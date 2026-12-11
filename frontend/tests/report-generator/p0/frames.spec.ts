import { describe, expect, it } from "vitest"
import { buildPhaseFrames, frameMark, frameOutput } from "@/modules/report-generator/viewer/frames"
import type { ReportPhase, ReportStep } from "@/modules/report-generator/types"

function step(partial: Partial<ReportStep> & { index: number; tool: string }): ReportStep {
  return {
    input: "{}",
    output: "{}",
    images: [],
    ...partial,
  } as ReportStep
}

function phase(blocks: ReportPhase["blocks"]): ReportPhase {
  return { name: "登录", count: blocks.length, roles: blocks.length, blocks }
}

const EXEC_BLOCK = {
  role: "executor",
  label: "执行者",
  agent: "exec",
  items: [
    { kind: "text", text: "先截图确认页面。" },
    { kind: "tool", step: 1 },
    { kind: "thinking", text: "点登录按钮。" },
    { kind: "tool", step: 2 },
    { kind: "tool", step: 3 },
  ],
} as unknown as ReportPhase["blocks"][number]

const STEPS = [
  step({
    index: 1,
    tool: "adb_screenshot",
    images: [{ key: "shot-1.png", media_type: "image/png" }],
  }),
  step({ index: 2, tool: "adb_tap", input: '{"nx":0.5,"ny":0.25}' }),
  step({ index: 3, tool: "adb_swipe", input: '{"nx1":0.2,"ny1":0.8,"nx2":0.2,"ny2":0.3}' }),
]

describe("报告帧标注几何", () => {
  it("点按给归一化坐标，滑动给起终点", () => {
    expect(frameMark(STEPS[1])).toEqual({ kind: "dot", x: 0.5, y: 0.25 })
    expect(frameMark(STEPS[2])).toEqual({ kind: "swipe", x: 0.2, y: 0.8, x2: 0.2, y2: 0.3 })
  })

  it("截图与结构化输出没有标注", () => {
    expect(frameMark(STEPS[0])).toBeNull()
    expect(
      frameMark(step({ index: 9, tool: "GenerateStructuredOutput", input: '{"passed":true}' })),
    ).toBeNull()
  })

  it("输出写成人话", () => {
    expect(frameOutput(STEPS[1])).toBe("点 (0.5, 0.25)")
    expect(frameOutput(STEPS[2])).toBe("滑 (0.2, 0.8) → (0.2, 0.3)")
    expect(frameOutput(step({ index: 8, tool: "adb_press_key", input: '{"key":"home"}' }))).toBe(
      "键 home",
    )
    expect(frameOutput(STEPS[0])).toBe("无按键")
  })
})

describe("报告帧配对", () => {
  it("动作取它前面那张截图，两个动作共用一张也各自成帧", () => {
    const rows = buildPhaseFrames([phase([EXEC_BLOCK])], STEPS)

    expect(rows).toHaveLength(1)
    expect(rows[0].exec).toHaveLength(2)
    expect(rows[0].exec[0]).toMatchObject({
      shotKey: "shot-1.png",
      actionTool: "adb_tap",
      output: "点 (0.5, 0.25)",
    })
    expect(rows[0].exec[0].intent).toBe("点登录按钮")
    expect(rows[0].exec[1].actionTool).toBe("adb_swipe")
  })

  it("块内没有干净截图时退回网格截图", () => {
    const grid = step({
      index: 4,
      tool: "adb_screenshot_grid",
      images: [{ key: "grid-4.png", media_type: "image/png" }],
    })
    const tap = step({ index: 5, tool: "adb_tap", input: '{"nx":0.1,"ny":0.2}' })
    const block = {
      role: "executor",
      label: "执行者",
      agent: "exec",
      items: [
        { kind: "tool", step: 4 },
        { kind: "tool", step: 5 },
      ],
    } as unknown as ReportPhase["blocks"][number]

    const rows = buildPhaseFrames([phase([block])], [...STEPS, grid, tap])
    expect(rows[0].exec[0].shotKey).toBe("grid-4.png")
  })

  it("验收块只出一帧，并带断言原文", () => {
    const verifier = {
      role: "verifier",
      label: "验收者",
      agent: "ver",
      items: [
        { kind: "tool", step: 1 },
        { kind: "tool", step: 6 },
      ],
    } as unknown as ReportPhase["blocks"][number]

    const rows = buildPhaseFrames(
      [phase([verifier])],
      [
        ...STEPS,
        step({ index: 6, tool: "GenerateStructuredOutput", input: '{"message":"首页已出现"}' }),
      ],
    )

    expect(rows[0].exec).toHaveLength(0)
    expect(rows[0].verify).toHaveLength(1)
    expect(rows[0].verify[0].assertion).toBe("首页已出现")
    expect(rows[0].verify[0].mark).toBeNull()
  })
})
