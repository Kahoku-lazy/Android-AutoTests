import { describe, expect, it } from "vitest"
import { buildCategoryBarOption } from "@/modules/dashboard/helpers/categoryBar"

describe("用例库柱状图配置", () => {
  it("六项标签生成六根柱且与数值一一对应", () => {
    const option = buildCategoryBarOption({
      labels: ["H6810", "网关联调", "智能音箱", "空调控制", "灯带回归", "门锁专项"],
      values: [186, 143, 121, 96, 74, 63],
    })

    expect(option.xAxis.data).toHaveLength(6)
    expect(option.series).toHaveLength(1)
    expect(option.series[0].type).toBe("bar")
    expect(option.series[0].data).toEqual([186, 143, 121, 96, 74, 63])
  })

  it("分类轴不跳过标签，零值也占一根柱", () => {
    const option = buildCategoryBarOption({
      labels: ["空项目", "有项目"],
      values: [0, 5],
    }) as any

    expect(option.xAxis.axisLabel.interval).toBe(0)
    expect(option.series[0].data).toEqual([0, 5])
  })

  it("纵轴用整数刻度，不再靠四舍五入伪造整数", () => {
    const option = buildCategoryBarOption({ labels: ["a"], values: [1] }) as any

    expect(option.yAxis.minInterval).toBe(1)
    expect(option.yAxis.axisLabel.formatter).toBeUndefined()
  })

  it("超长项目名截断显示，完整名称留在提示里", () => {
    const option = buildCategoryBarOption({
      labels: ["一个特别特别长的用例项目名称"],
      values: [1],
    }) as any

    expect(option.xAxis.axisLabel.overflow).toBe("truncate")
    expect(option.xAxis.axisLabel.width).toBe(96)
  })

  it("柱顶留出标签高度", () => {
    const option = buildCategoryBarOption({ labels: ["a"], values: [1] }) as any

    expect(option.grid.top).toBe(32)
  })

  it("柱状用墨色描边区分白底", () => {
    const option = buildCategoryBarOption({ labels: ["a"], values: [1] })

    expect(option.series[0].itemStyle.borderWidth).toBe(1)
    expect(option.series[0].itemStyle.borderColor).toBeTruthy()
  })

  it("每根柱在柱顶标出数量，零值也标", () => {
    const option = buildCategoryBarOption({
      labels: ["空项目", "有项目"],
      values: [0, 5],
    }) as any
    const label = option.series[0].label

    expect(label.show).toBe(true)
    expect(label.position).toBe("top")
    expect(label.formatter({ value: 0 })).toBe("0")
    expect(label.formatter({ value: 5 })).toBe("5")
  })

  it("横轴 20px、纵轴 18px、柱顶 20px 三档分开", () => {
    const option = buildCategoryBarOption({ labels: ["a"], values: [1] }) as any

    expect(option.xAxis.axisLabel.fontSize).toBe(20)
    expect(option.yAxis.axisLabel.fontSize).toBe(18)
    expect(option.series[0].label.fontSize).toBe(20)
  })

  it("项目名含标记时按字面进入提示文本", () => {
    const option = buildCategoryBarOption({
      labels: ["<img src=x onerror=alert(1)>"],
      values: [3],
    }) as any
    const html = option.tooltip.formatter([{ dataIndex: 0 }])

    expect(html).toContain("&lt;img src=x onerror=alert(1)&gt;")
    expect(html).not.toContain("<img src=x")
    expect(html).toContain("3")
  })

  it("数值被强转成字符串时同样转义", () => {
    const option = buildCategoryBarOption({
      labels: ["项目"],
      values: ["<b>5</b>" as unknown as number],
    }) as any
    const html = option.tooltip.formatter([{ dataIndex: 0 }])

    expect(html).not.toContain("<b>5</b>")
    expect(html).toContain("&lt;b&gt;5&lt;/b&gt;")
  })
})
