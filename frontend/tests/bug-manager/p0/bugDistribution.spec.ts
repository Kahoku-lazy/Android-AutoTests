import { describe, expect, it } from "vitest"
import {
  BUG_CATEGORY_BARS,
  BUG_STATUS_SLICES,
  buildDistributionOption,
  categorySeriesData,
  statusSeriesData,
} from "@/modules/bug-manager/helpers/bugDistribution"
import type { BugSummary } from "@/modules/bug-manager/types"

const SUMMARY: BugSummary = {
  total: 15,
  ui_automation: 5,
  case_authoring: 7,
  requirement_breakdown: 3,
  open: 4,
  resolved: 6,
  ignored: 2,
}

const ZERO: BugSummary = {
  total: 0,
  ui_automation: 0,
  case_authoring: 0,
  requirement_breakdown: 0,
  open: 0,
  resolved: 0,
  ignored: 0,
}

const OPEN_ONLY: BugSummary = {
  ...ZERO,
  total: 3,
  open: 3,
  ui_automation: 3,
}

describe("statusSeriesData", () => {
  it("按 待处理/已解决/已忽略 顺序取 summary 数值", () => {
    const data = statusSeriesData(SUMMARY)
    expect(data.map((d) => d.name)).toEqual(["待处理", "已解决", "已忽略"])
    expect(data.map((d) => d.value)).toEqual([4, 6, 2])
    expect(BUG_STATUS_SLICES).toHaveLength(3)
  })

  it("全零时全部为 0", () => {
    expect(statusSeriesData(ZERO).map((d) => d.value)).toEqual([0, 0, 0])
  })
})

describe("categorySeriesData", () => {
  it("按 UI 自动化/测试用例编写/需求拆解 顺序取 summary 数值", () => {
    const data = categorySeriesData(SUMMARY)
    expect(data.map((d) => d.value)).toEqual([5, 7, 3])
    expect(BUG_CATEGORY_BARS.map((bar) => bar.label)).toEqual([
      "UI 自动化",
      "测试用例编写",
      "需求拆解",
    ])
  })
})

const OWNERS = [
  { name: "admin", count: 9 },
  { name: "zhiyan", count: 6 },
]

describe("buildDistributionOption", () => {
  it("不再绘制圆心总数文字", () => {
    const option = buildDistributionOption(SUMMARY, OWNERS) as any
    expect("graphic" in option).toBe(false)
  })

  it("两张饼图都是百分比在内、名称在外", () => {
    const option = buildDistributionOption(SUMMARY, OWNERS) as any
    const statusVisible = option.series[0]
    const statusNamed = option.series[1]
    const categoryVisible = option.series[2]
    const categoryNamed = option.series[3]

    expect(statusVisible.type).toBe("pie")
    expect(statusVisible.label.position).toBe("inside")
    expect(statusVisible.label.formatter).toBe("{d}%")
    expect(statusNamed.label.position).toBe("outside")
    expect(statusNamed.label.formatter).toBe("{b}")
    expect(statusNamed.silent).toBe(true)

    expect(categoryVisible.type).toBe("pie")
    expect(categoryVisible.label.position).toBe("inside")
    expect(categoryNamed.label.position).toBe("outside")
    expect(categoryNamed.label.formatter).toBe("{b}")
  })

  it("两饼一柱与图例数据同源", () => {
    const option = buildDistributionOption(SUMMARY, OWNERS) as any
    expect(option.series).toHaveLength(5)
    expect(option.series[0].data).toEqual(statusSeriesData(SUMMARY))
    expect(option.series[2].data).toEqual(categorySeriesData(SUMMARY))
    expect(option.series[4].type).toBe("bar")
    expect(option.series[4].data).toEqual([9, 6])
    expect(option.xAxis.data).toEqual(["admin", "zhiyan"])
  })

  it("标签层不重复上色，只画外置标签", () => {
    const option = buildDistributionOption(SUMMARY, OWNERS) as any
    const overlayColors = (series: any) => series.data.map((item: any) => item.itemStyle.color)

    expect(overlayColors(option.series[1])).toEqual(["transparent", "transparent", "transparent"])
    expect(overlayColors(option.series[3])).toEqual(["transparent", "transparent", "transparent"])
  })

  it("计数为 0 的切片不进饼图数据", () => {
    const option = buildDistributionOption(OPEN_ONLY, []) as any

    expect(option.series[0].data.map((item: any) => item.name)).toEqual(["待处理"])
    expect(option.series[1].data).toHaveLength(1)
    expect(option.series[2].data.map((item: any) => item.name)).toEqual(["UI 自动化"])
    expect(option.series[3].data).toHaveLength(1)
  })

  it("没有归属人时柱图与横轴为空", () => {
    const option = buildDistributionOption(SUMMARY) as any

    expect(option.series[4].data).toEqual([])
    expect(option.xAxis.data).toEqual([])
  })
})
