import { escapeHtml } from "@/shared/helpers/html"
import {
  CHART_INK,
  CHART_SERIES,
  CHART_SUCCESS,
  chartBase,
  chartCategoryAxis,
  chartCountAxis,
  chartGrid,
  chartLegend,
  chartTextStyle,
  chartTooltip,
} from "./chartTheme"
import type { WorkflowProgressItem } from "@/shared/types/dashboard"

const DONE_COLOR = CHART_SUCCESS
const RUNNING_COLOR = CHART_SERIES[1]

export function buildWorkflowProgressOption(items: WorkflowProgressItem[]) {
  return {
    ...chartBase(),
    grid: { ...chartGrid(), bottom: 56 },
    tooltip: chartTooltip({
      formatter: (params: { dataIndex?: number }[]) => {
        const index = params[0]?.dataIndex ?? 0
        const item = items[index]
        if (!item) return ""
        return `<b>${escapeHtml(item.name)}</b><br/>已完成：${escapeHtml(item.done)}<br/>进行中：${escapeHtml(item.running)}`
      },
    }),
    xAxis: chartCategoryAxis(items.map((item) => item.name)),
    yAxis: chartCountAxis(),
    series: [
      {
        name: "已完成",
        type: "bar",
        barMaxWidth: 40,
        data: items.map((item) => item.done),
        color: DONE_COLOR,
        itemStyle: { color: DONE_COLOR, borderColor: CHART_INK, borderWidth: 1 },
      },
      {
        name: "进行中",
        type: "bar",
        barMaxWidth: 40,
        data: items.map((item) => item.running),
        color: RUNNING_COLOR,
        itemStyle: { color: RUNNING_COLOR, borderColor: CHART_INK, borderWidth: 1 },
      },
    ],
    legend: chartLegend({
      itemWidth: 14,
      itemHeight: 14,
      textStyle: { ...chartTextStyle(), color: CHART_INK, fontSize: 20 },
    }),
  }
}
