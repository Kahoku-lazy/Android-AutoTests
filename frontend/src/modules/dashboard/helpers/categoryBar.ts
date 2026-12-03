import { escapeHtml } from "@/shared/helpers/html"
import {
  CHART_INK,
  CHART_SERIES,
  chartBase,
  chartCategoryAxis,
  chartCountAxis,
  chartGrid,
  chartTextStyle,
  chartTooltip,
} from "./chartTheme"

export interface CategoryBarConfig {
  labels: string[]
  values: number[]
  seriesName?: string
  unit?: string
  color?: string
}

export function buildCategoryBarOption(config: CategoryBarConfig) {
  const seriesName = config.seriesName ?? "数量"
  const unit = config.unit ?? ""
  const color = config.color || CHART_SERIES[0]

  return {
    ...chartBase(),
    grid: { ...chartGrid(), top: 32 },
    tooltip: chartTooltip({
      formatter: (params: { dataIndex?: number }[]) => {
        const index = params[0]?.dataIndex ?? 0
        return `<b>${escapeHtml(config.labels[index] ?? "")}</b><br/>${escapeHtml(seriesName)}：${escapeHtml(config.values[index] ?? 0)}${escapeHtml(unit)}`
      },
    }),
    xAxis: chartCategoryAxis(config.labels),
    yAxis: chartCountAxis(),
    series: [
      {
        name: seriesName,
        type: "bar",
        barMaxWidth: 56,
        data: config.values,
        itemStyle: { color, borderColor: CHART_INK, borderWidth: 1 },
        label: {
          show: true,
          position: "top",
          color: CHART_INK,
          fontWeight: 700,
          formatter: (params: { value?: number }) => String(params.value ?? 0),
          ...chartTextStyle(),
          fontSize: 20,
        },
      },
    ],
  }
}
