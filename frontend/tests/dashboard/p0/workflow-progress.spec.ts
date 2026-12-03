import { describe, expect, it } from "vitest"
import { buildWorkflowProgressOption } from "@/modules/dashboard/helpers/workflowProgress"

const items = [
  { name: "UI执行", done: 42, running: 5 },
  { name: "用例助手", done: 31, running: 2 },
]

describe("工作流进度图配置", () => {
  it("按工作流出两条系列：已完成与进行中", () => {
    const option = buildWorkflowProgressOption(items) as any

    expect(option.xAxis.data).toEqual(["UI执行", "用例助手"])
    expect(option.series).toHaveLength(2)
    expect(option.series[0].name).toBe("已完成")
    expect(option.series[1].name).toBe("进行中")
    expect(option.series[0].data).toEqual([42, 31])
    expect(option.series[1].data).toEqual([5, 2])
  })

  it("横轴 20、纵轴 18、图例 20", () => {
    const option = buildWorkflowProgressOption(items) as any

    expect(option.xAxis.axisLabel.fontSize).toBe(20)
    expect(option.yAxis.axisLabel.fontSize).toBe(18)
    expect(option.legend.textStyle.fontSize).toBe(20)
  })

  it("空列表也能生成合法配置", () => {
    const option = buildWorkflowProgressOption([]) as any

    expect(option.xAxis.data).toEqual([])
    expect(option.series[0].data).toEqual([])
    expect(option.series[1].data).toEqual([])
  })

  it("纵轴整数刻度，横轴标签截断，图例让出底部空间", () => {
    const option = buildWorkflowProgressOption(items) as any

    expect(option.yAxis.minInterval).toBe(1)
    expect(option.xAxis.axisLabel.overflow).toBe("truncate")
    expect(option.xAxis.axisLabel.width).toBe(96)
    expect(option.grid.bottom).toBe(56)
  })

  it("工作流名含标记时按字面进入提示文本", () => {
    const option = buildWorkflowProgressOption([
      { name: "<b onmouseover=alert(1)>x</b>", done: 2, running: 1 },
    ]) as any
    const html = option.tooltip.formatter([{ dataIndex: 0 }])

    expect(html).toContain("&lt;b onmouseover=alert(1)&gt;x&lt;/b&gt;")
    expect(html).not.toContain("<b onmouseover")
    expect(html).toContain("2")
  })

  it("计数被强转成字符串时同样转义", () => {
    const option = buildWorkflowProgressOption([
      {
        name: "w",
        done: "<i>3</i>" as unknown as number,
        running: 1,
      },
    ]) as any
    const html = option.tooltip.formatter([{ dataIndex: 0 }])

    expect(html).not.toContain("<i>3</i>")
    expect(html).toContain("&lt;i&gt;3&lt;/i&gt;")
  })
})
