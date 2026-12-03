import { describe, expect, it } from "vitest"
import { buildModelTooltip } from "@/modules/dashboard/helpers/modelLineTooltip"

const context = {
  labels: ["11/26", "11/27"],
  series: [
    { name: "deepseek-chat", tokens: [1200000, 800], cost: [1.2, 0.8] },
    { name: "<img src=x onerror=alert(1)>", tokens: [10, 20], cost: [0.1, 0.2] },
  ],
  cost: [1.3, 1.0],
  unit: "元",
}

const costIndex = context.series.length

describe("模型用量图 tooltip", () => {
  it("日期与模型名按字面出现，不插入标签", () => {
    const html = buildModelTooltip(
      [{ seriesName: "<img src=x onerror=alert(1)>", marker: "", dataIndex: 0, seriesIndex: 1 }],
      context,
    )

    expect(html).toContain("&lt;img src=x onerror=alert(1)&gt;")
    expect(html).not.toContain("<img src=x")
  })

  it("日期标签同样转义", () => {
    const html = buildModelTooltip(
      [{ seriesName: "deepseek-chat", marker: "", dataIndex: 0, seriesIndex: 0 }],
      { ...context, labels: ["<b>11/26</b>", "11/27"] },
    )

    expect(html).toContain("&lt;b&gt;11/26&lt;/b&gt;")
    expect(html).not.toContain("<b>11/26</b>")
  })

  it("token 紧凑单位与费用三位有效数字保持原格式", () => {
    const html = buildModelTooltip(
      [{ seriesName: "deepseek-chat", marker: "", dataIndex: 0, seriesIndex: 0 }],
      context,
    )

    expect(html).toContain("1.20M")
    expect(html).toContain("1.2")
    expect(html).toContain("元")
  })

  it("费用系列按系列序号识别，回退到全模型合计", () => {
    const html = buildModelTooltip(
      [{ seriesName: "每日费用", marker: "", dataIndex: 1, seriesIndex: costIndex }],
      context,
    )

    expect(html).toContain("每日费用")
    expect(html).toContain("1")
  })

  it("模型恰好叫「每日费用」时仍按模型行渲染，不被当成合计费用", () => {
    const html = buildModelTooltip(
      [{ seriesName: "每日费用", marker: "", dataIndex: 0, seriesIndex: 0 }],
      {
        ...context,
        series: [{ name: "每日费用", tokens: [100], cost: [0.5] }],
        cost: [0.5],
      },
    )

    expect(html).toContain("token")
    expect(html).not.toContain(`每日费用：<b style="color:`)
  })

  it("同名模型按序号取到各自的数据行", () => {
    const html = buildModelTooltip(
      [{ seriesName: "同名", marker: "", dataIndex: 1, seriesIndex: 1 }],
      {
        ...context,
        series: [
          { name: "同名", tokens: [1, 2], cost: [0.1, 0.2] },
          { name: "同名", tokens: [30, 40], cost: [3, 4] },
        ],
      },
    )

    expect(html).toContain("40")
  })
})
