import { CARD_FONT_SIZE_14 } from "@/shared/helpers/chartFont"
import { BUG_CATEGORY_LABELS, BUG_STATUS_LABELS } from "../constants"
import type { BugCategory, BugOwner, BugStatus, BugSummary } from "../types"

const CHART_INK = "#1e1e24"
const CHART_AXIS_TEXT = "#6b6b74"
const CHART_AXIS_LINE = "rgba(30,30,36,0.15)"
const CHART_SPLIT_LINE = "rgba(30,30,36,0.08)"
const CHART_LABEL_LINE = "rgba(30,30,36,0.35)"
const CHART_SLICE_BORDER = "#ffffff"
const CHART_SLICE_SHADOW = "rgba(30,30,36,0.16)"
const CHART_OWNER_BAR = "#6b7fd7"

const STATUS_COLORS: Record<BugStatus, string> = {
  open: "#e0a72e",
  resolved: "#4caf50",
  ignored: "#9aa0a6",
}

const CATEGORY_COLORS: Record<BugCategory, string> = {
  ui_automation: "#a97cf0",
  case_authoring: "#4ecdc4",
  requirement_breakdown: "#e08e45",
}

const STATUS_ORDER: BugStatus[] = ["open", "resolved", "ignored"]

const CATEGORY_ORDER: BugCategory[] = ["ui_automation", "case_authoring", "requirement_breakdown"]

export const BUG_STATUS_SLICES = STATUS_ORDER.map((key) => ({
  key,
  label: BUG_STATUS_LABELS[key],
  color: STATUS_COLORS[key],
}))

export const BUG_CATEGORY_BARS = CATEGORY_ORDER.map((key) => ({
  key,
  label: BUG_CATEGORY_LABELS[key],
  color: CATEGORY_COLORS[key],
}))

export const BUG_STATUS_CENTER = ["17%", "50%"] as const

export const BUG_CATEGORY_CENTER = ["50%", "50%"] as const

export const BUG_PIE_RADIUS = "58%"

const PIE_LABEL = {
  show: true,
  position: "inside",
  formatter: "{d}%",
  color: CHART_INK,
  fontSize: CARD_FONT_SIZE_14,
  fontWeight: 600,
} as const

const PIE_OUTSIDE_LABEL = {
  show: true,
  position: "outside",
  formatter: "{b}",
  color: CHART_INK,
  fontSize: CARD_FONT_SIZE_14,
  fontWeight: 600,
} as const

const PIE_LINE = {
  show: true,
  length: 12,
  length2: 12,
  lineStyle: { color: CHART_LABEL_LINE, width: 1 },
} as const

const PIE_ITEM = {
  borderColor: CHART_SLICE_BORDER,
  borderWidth: 2,
  shadowBlur: 10,
  shadowColor: CHART_SLICE_SHADOW,
  shadowOffsetX: 2,
  shadowOffsetY: 3,
} as const

const PIE_BASE = {
  type: "pie",
  radius: BUG_PIE_RADIUS,
  startAngle: 0,
  minAngle: 8,
  avoidLabelOverlap: true,
} as const

export interface BugPieDatum {
  name: string
  value: number
  itemStyle: { color: string }
}

export function statusSeriesData(summary: BugSummary): BugPieDatum[] {
  return BUG_STATUS_SLICES.map((slice) => ({
    name: slice.label,
    value: summary[slice.key],
    itemStyle: { color: slice.color },
  }))
}

export function categorySeriesData(summary: BugSummary): BugPieDatum[] {
  return BUG_CATEGORY_BARS.map((bar) => ({
    name: bar.label,
    value: summary[bar.key],
    itemStyle: { color: bar.color },
  }))
}

function pieSeries(name: string, center: readonly string[], data: BugPieDatum[]) {
  const slices = {
    ...PIE_BASE,
    name,
    center: [...center],
    label: PIE_LABEL,
    labelLine: { show: false },
    labelLayout: { hideOverlap: true },
    emphasis: { scale: true, scaleSize: 4 },
    itemStyle: PIE_ITEM,
    data,
  }
  const labels = {
    ...PIE_BASE,
    name,
    center: [...center],
    silent: true,
    legendHoverLink: false,
    emphasis: { scale: false },
    itemStyle: { color: "transparent", borderWidth: 0, shadowBlur: 0 },
    label: PIE_OUTSIDE_LABEL,
    labelLine: PIE_LINE,
    data: data.map((item) => ({ ...item, itemStyle: { color: "transparent" } })),
  }
  return [slices, labels]
}

export function buildDistributionOption(summary: BugSummary, owners: BugOwner[] = []) {
  const statusPie = statusSeriesData(summary).filter((item) => item.value > 0)
  const categoryPie = categorySeriesData(summary).filter((item) => item.value > 0)
  const ownerNames = owners.map((owner) => owner.name)
  const ownerCounts = owners.map((owner) => owner.count)

  return {
    animationDuration: 500,
    tooltip: {
      trigger: "item",
    },
    grid: { left: "68%", right: 16, top: 40, bottom: 12, containLabel: true },
    xAxis: {
      type: "category",
      data: ownerNames,
      axisTick: { show: false },
      axisLine: { lineStyle: { color: CHART_AXIS_LINE } },
      axisLabel: {
        color: CHART_INK,
        fontSize: CARD_FONT_SIZE_14,
        interval: 0,
        rotate: ownerNames.length > 4 ? 30 : 0,
      },
    },
    yAxis: {
      type: "value",
      minInterval: 1,
      axisLabel: { color: CHART_AXIS_TEXT, fontSize: CARD_FONT_SIZE_14 },
      splitLine: { lineStyle: { color: CHART_SPLIT_LINE } },
    },
    series: [
      ...pieSeries("处理状态", BUG_STATUS_CENTER, statusPie),
      ...pieSeries("任务类型", BUG_CATEGORY_CENTER, categoryPie),
      {
        name: "BUG 归属",
        type: "bar",
        barMaxWidth: 34,
        itemStyle: {
          color: CHART_OWNER_BAR,
          borderWidth: 1.5,
          borderColor: CHART_INK,
          borderRadius: [4, 4, 0, 0],
        },
        label: {
          show: true,
          position: "top",
          color: CHART_INK,
          fontSize: CARD_FONT_SIZE_14,
          fontWeight: 600,
        },
        data: ownerCounts,
      },
    ],
  }
}
