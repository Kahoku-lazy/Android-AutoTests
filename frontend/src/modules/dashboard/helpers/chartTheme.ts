import {
  CARD_FONT_FAMILY,
  CARD_FONT_SIZE,
  CARD_FONT_SIZE_18,
  CARD_FONT_SIZE_LG,
} from "@/shared/helpers/chartFont"

export const CHART_INK = "#1e1e24"
export const CHART_AXIS_TEXT = "#999"
export const CHART_AXIS_LINE = "#e8ecf1"
export const CHART_SPLIT_LINE = "#f0ede8"
export const CHART_SUCCESS = "#6BCB77"

export const CHART_COST_LINE = "#b2710c"
export const CHART_TOKEN_TEXT = "#14857c"

export const CHART_SERIES = ["#4ECDC4", "#F7C948", "#A78BFA", "#FFB5A7", "#89CFF0", "#7C6F83"]

export function chartTextStyle() {
  return { fontFamily: CARD_FONT_FAMILY, fontSize: CARD_FONT_SIZE }
}

export function chartGrid() {
  return { top: 16, right: 8, bottom: 36, left: 8, containLabel: true }
}

export function chartBase() {
  return {
    animation: true,
    animationDuration: 800,
    textStyle: chartTextStyle(),
    grid: chartGrid(),
  }
}

export function chartTooltip(extra: Record<string, unknown> = {}) {
  return {
    trigger: "axis",
    textStyle: { ...chartTextStyle(), color: CHART_INK },
    ...extra,
  }
}

export function chartLegend(extra: Record<string, unknown> = {}) {
  return {
    bottom: 0,
    itemWidth: 12,
    itemHeight: 12,
    textStyle: { ...chartTextStyle(), color: CHART_INK, fontWeight: 700 },
    ...extra,
  }
}

export function chartAxisLine() {
  return { lineStyle: { color: CHART_AXIS_LINE } }
}

export function chartSplitLine() {
  return { lineStyle: { color: CHART_SPLIT_LINE } }
}

export function chartAxisLabel(extra: Record<string, unknown> = {}) {
  return { ...chartTextStyle(), color: CHART_AXIS_TEXT, ...extra }
}

export function chartCategoryAxis(labels: string[]) {
  return {
    type: "category",
    data: labels,
    axisTick: { show: false },
    axisLine: chartAxisLine(),
    axisLabel: chartAxisLabel({
      fontWeight: 600,
      interval: 0,
      width: 96,
      overflow: "truncate",
      fontSize: CARD_FONT_SIZE_LG,
    }),
  }
}

export function chartCountAxis() {
  return {
    type: "value",
    minInterval: 1,
    splitLine: chartSplitLine(),
    axisLabel: chartAxisLabel({ fontSize: CARD_FONT_SIZE_18 }),
  }
}
