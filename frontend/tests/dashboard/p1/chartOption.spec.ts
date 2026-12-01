import { describe, expect, it, vi } from "vitest"
import { mount } from "@vue/test-utils"
import type { Component } from "vue"

const captured = vi.hoisted(() => ({ build: null as null | (() => unknown) }))

vi.mock("@/shared/composables/useECharts", async () => {
  const { ref } = await import("vue")
  return {
    useECharts: (build: () => unknown) => {
      captured.build = build
      return { container: ref(null) }
    },
  }
})

import TrendBarChart from "@/modules/dashboard/components/TrendBarChart.vue"
import ModelLineChart from "@/modules/dashboard/components/ModelLineChart.vue"
import TodayUsageChart from "@/modules/dashboard/components/TodayUsageChart.vue"
import {
  CHART_AXIS_LINE,
  CHART_AXIS_TEXT,
  CHART_FAILED,
  CHART_SERIES,
  CHART_SPLIT_LINE,
  CHART_SUCCESS,
  chartAxisLabel,
  chartBase,
  chartGrid,
} from "@/modules/dashboard/helpers/chartTheme"

type Option = Record<string, unknown>

function normalize(value: unknown): unknown {
  if (typeof value === "function") return "[function]"
  if (Array.isArray(value)) return value.map(normalize)
  if (value && typeof value === "object") {
    return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, normalize(v)]))
  }
  return value
}

function buildOf(component: Component, props: Record<string, unknown> = {}): Option {
  captured.build = null
  mount(component, { props })
  expect(captured.build).toBeTypeOf("function")
  return normalize(captured.build!()) as Option
}

function seriesOf(option: Option): Array<Record<string, unknown>> {
  return option.series as Array<Record<string, unknown>>
}

describe("[P1] chartTheme 契约", () => {
  it("grid / 字号字体 / 轴色取自同一处", () => {
    expect(chartGrid()).toEqual({ top: 16, right: 8, bottom: 36, left: 8, containLabel: true })
    expect(chartBase().grid).toEqual(chartGrid())
    expect(chartBase().textStyle).toMatchObject({ fontSize: 16 })
    expect(chartAxisLabel()).toEqual({
      fontFamily: chartBase().textStyle.fontFamily,
      fontSize: 16,
      color: CHART_AXIS_TEXT,
    })
    expect(CHART_AXIS_LINE).toBe("#e8ecf1")
    expect(CHART_SPLIT_LINE).toBe("#f0ede8")
  })
})

describe("[P1] 图表 option 契约", () => {
  it("TrendBarChart：数据形状与成功/失败配色", () => {
    const option = buildOf(TrendBarChart, {
      chart: { labels: ["11-24", "11-25"], success: [3, 5], failed: [1, 0] },
    })
    const series = seriesOf(option)

    expect(option.grid).toEqual(chartGrid())
    expect(option.xAxis).toMatchObject({
      data: ["11-24", "11-25"],
      axisLine: { lineStyle: { color: CHART_AXIS_LINE } },
    })
    expect(option.yAxis).toMatchObject({ splitLine: { lineStyle: { color: CHART_SPLIT_LINE } } })
    expect(series.map((s) => s.name)).toEqual(["任务成功", "任务失败"])
    expect(series.map((s) => s.color)).toEqual([CHART_SUCCESS, CHART_FAILED])
    expect(series.map((s) => s.data)).toEqual([[3, 5], [1, 0]])

    expect(option).toMatchSnapshot()
  })

  it("ModelLineChart：系列色按序取色板", () => {
    const option = buildOf(ModelLineChart, {
      labels: ["11-24"],
      series: [
        { name: "A", tokens: [1], cost: [0.1] },
        { name: "B", tokens: [2], cost: [0.2] },
      ],
    })
    const series = seriesOf(option)

    expect(option.legend).toMatchObject({ type: "scroll" })
    expect(option.xAxis).toMatchObject({ axisLabel: { fontWeight: 600 } })
    expect(series.map((s) => s.color)).toEqual([CHART_SERIES[0], CHART_SERIES[1]])
    expect(series[0].data).toEqual([1])

    expect(option).toMatchSnapshot()
  })

  it("TodayUsageChart：双轴、面积渐变只在 token 系列", () => {
    const option = buildOf(TodayUsageChart, {
      series: [
        { name: "Token", data: [[1, 10]], color: CHART_SERIES[0], axisIndex: 0, unit: "token" },
        { name: "费用", data: [[1, 0.5]], color: CHART_SERIES[1], axisIndex: 1, unit: "cost" },
      ],
    })
    const series = seriesOf(option)
    const yAxis = option.yAxis as Array<Record<string, unknown>>

    expect(yAxis).toHaveLength(2)
    expect(yAxis[1].splitLine).toEqual({ show: false })
    expect(series[0].areaStyle).toBeTruthy()
    expect(series[1].areaStyle).toBeUndefined()
    expect((series[0].itemStyle as Record<string, unknown>).borderColor).toBe("#fffef5")

    expect(option).toMatchSnapshot()
  })
})
