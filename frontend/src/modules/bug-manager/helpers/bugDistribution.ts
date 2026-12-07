import type { BugOwner, BugSummary } from "../types"

export const BUG_STATUS_SLICES = [
  { key: "open", label: "待处理", color: "#e0a72e" },
  { key: "resolved", label: "已解决", color: "#4caf50" },
  { key: "ignored", label: "已忽略", color: "#9aa0a6" },
] as const

export const BUG_CATEGORY_BARS = [
  { key: "ui_automation", label: "UI 自动化", color: "#a97cf0" },
  { key: "case_authoring", label: "用例编写", color: "#4ecdc4" },
  { key: "requirement_breakdown", label: "需求拆解", color: "#e08e45" },
] as const

export const BUG_STATUS_CENTER = ["17%", "50%"] as const

export const BUG_CATEGORY_CENTER = ["50%", "50%"] as const

export const BUG_PIE_RADIUS = "58%"

const PIE_LABEL = {
  show: true,
  position: "inside",
  formatter: "{d}%",
  color: "#1e1e24",
  fontSize: 14,
  fontWeight: 600,
} as const

const PIE_OUTSIDE_LABEL = {
  show: true,
  position: "outside",
  formatter: "{b}",
  color: "#1e1e24",
  fontSize: 14,
  fontWeight: 600,
} as const

const PIE_LINE = {
  show: true,
  length: 12,
  length2: 12,
  lineStyle: { color: "rgba(30,30,36,0.35)", width: 1 },
} as const

const PIE_ITEM = {
  borderColor: "#ffffff",
  borderWidth: 2,
  shadowBlur: 10,
  shadowColor: "rgba(30,30,36,0.16)",
  shadowOffsetX: 2,
  shadowOffsetY: 3,
} as const

export function statusSeriesData(summary: BugSummary) {
  return BUG_STATUS_SLICES.map((slice) => ({
    name: slice.label,
    value: summary[slice.key],
    itemStyle: { color: slice.color },
  }))
}

export function categorySeriesData(summary: BugSummary) {
  return BUG_CATEGORY_BARS.map((bar) => ({
    name: bar.label,
    value: summary[bar.key],
    itemStyle: { color: bar.color },
  }))
}

function pieSeries(name: string, center: readonly string[], data: unknown[]) {
  return [
    {
      name,
      type: "pie",
      radius: BUG_PIE_RADIUS,
      center: [...center],
      startAngle: 0,
      minAngle: 8,
      avoidLabelOverlap: true,
      label: PIE_LABEL,
      labelLine: { show: false },
      labelLayout: { hideOverlap: true },
      emphasis: { scale: true, scaleSize: 4 },
      itemStyle: PIE_ITEM,
      data,
    },
    {
      name,
      type: "pie",
      radius: BUG_PIE_RADIUS,
      center: [...center],
      startAngle: 0,
      minAngle: 8,
      avoidLabelOverlap: true,
      silent: true,
      legendHoverLink: false,
      emphasis: { scale: false },
      itemStyle: { color: "transparent", borderWidth: 0, shadowBlur: 0 },
      label: PIE_OUTSIDE_LABEL,
      labelLine: PIE_LINE,
      data,
    },
  ]
}

export function buildDistributionOption(summary: BugSummary, owners: BugOwner[] = []) {
  const statusPie = statusSeriesData(summary).filter((item) => Number(item.value) > 0)
  const categoryPie = categorySeriesData(summary).filter((item) => Number(item.value) > 0)
  const ownerNames = owners.map((owner) => owner.name)
  const ownerCounts = owners.map((owner) => owner.count)

  return {
    animationDuration: 500,
    tooltip: {
      trigger: "item",
      textStyle: {},
    },
    grid: { left: "68%", right: 16, top: 40, bottom: 12, containLabel: true },
    xAxis: {
      type: "category",
      data: ownerNames,
      axisTick: { show: false },
      axisLine: { lineStyle: { color: "rgba(30,30,36,0.15)" } },
      axisLabel: {
        color: "#1e1e24",
        fontSize: 14,
        interval: 0,
        rotate: ownerNames.length > 4 ? 30 : 0,
      },
    },
    yAxis: {
      type: "value",
      minInterval: 1,
      axisLabel: { color: "#6b6b74", fontSize: 14 },
      splitLine: { lineStyle: { color: "rgba(30,30,36,0.08)" } },
    },
    series: [
      ...pieSeries("处理状态", BUG_STATUS_CENTER, statusPie),
      ...pieSeries("任务类型", BUG_CATEGORY_CENTER, categoryPie),
      {
        name: "BUG 归属",
        type: "bar",
        barMaxWidth: 34,
        itemStyle: {
          color: "#6b7fd7",
          borderWidth: 1.5,
          borderColor: "#1e1e24",
          borderRadius: [4, 4, 0, 0],
        },
        label: {
          show: true,
          position: "top",
          color: "#1e1e24",
          fontSize: 14,
          fontWeight: 600,
        },
        data: ownerCounts,
      },
    ],
  }
}
