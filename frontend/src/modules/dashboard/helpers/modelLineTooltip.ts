import { formatSignificant } from "@/shared/animations"
import { escapeHtml } from "@/shared/helpers/html"
import { CHART_COST_LINE, CHART_TOKEN_TEXT } from "./chartTheme"
import { tokenParts } from "@/shared/helpers/units"
import type { ModelDailySeries } from "@/shared/types/dashboard"

export const COST_SERIES = "每日费用"

export interface ModelTooltipContext {
  labels: string[]
  series: ModelDailySeries[]
  cost: number[]
  unit: string
}

export interface ModelTooltipParam {
  seriesName?: string
  marker?: string
  dataIndex?: number
  seriesIndex?: number
}

export function compactNumber(value: number): string {
  const parts = tokenParts(value)
  return `${parts.num}${parts.unit}`
}

export function buildModelTooltip(
  params: ModelTooltipParam[],
  context: ModelTooltipContext,
): string {
  if (!params.length) return ""
  const index = params[0].dataIndex ?? 0
  const costIndex = context.series.length
  const rows = params.map((item) => {
    const marker = item.marker ?? ""
    const seriesIndex = item.seriesIndex ?? -1
    if (seriesIndex === costIndex) {
      return `${marker}${COST_SERIES}：<b style="color:${CHART_COST_LINE}">${formatSignificant(
        context.cost[index] ?? 0,
        3,
      )} ${escapeHtml(context.unit)}</b>`
    }
    const found =
      context.series[seriesIndex] ?? context.series.find((row) => row.name === item.seriesName)
    const tokens = found?.tokens[index] ?? 0
    const cost = found?.cost[index] ?? 0
    return (
      `${marker}<b>${escapeHtml(item.seriesName ?? "")}</b>：` +
      `<b style="color:${CHART_TOKEN_TEXT}">${compactNumber(tokens)}</b> token · ` +
      `<b style="color:${CHART_COST_LINE}">${formatSignificant(cost, 3)} ${escapeHtml(context.unit)}</b>`
    )
  })
  return [`<b>${escapeHtml(context.labels[index] ?? "")}</b>`, ...rows].join("<br/>")
}
