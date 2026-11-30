<script setup lang="ts">
import { useECharts } from "@/shared/composables/useECharts"
import type { ExecutionChart } from "@/shared/types/dashboard"
import {
  CHART_FAILED,
  CHART_SUCCESS,
  chartAxisLabel,
  chartAxisLine,
  chartBase,
  chartLegend,
  chartMotion,
  chartSplitLine,
  chartTooltip,
} from "../helpers/chartTheme"

const props = withDefaults(defineProps<{ chart: ExecutionChart }>(), {
  chart: () => ({ labels: [], success: [], failed: [] }),
})

function buildOption() {
  const c = props.chart
  return {
    ...chartBase(),
    ...chartMotion(),
    tooltip: chartTooltip({ axisPointer: { type: "shadow" } }),
    legend: chartLegend({ itemGap: 20 }),
    xAxis: {
      type: "category",
      data: c.labels || [],
      axisLine: chartAxisLine(),
      axisTick: { show: false },
      axisLabel: chartAxisLabel({ fontWeight: 600 }),
    },
    yAxis: {
      type: "value",
      splitLine: chartSplitLine(),
      axisLabel: chartAxisLabel(),
    },
    series: [
      {
        name: "任务成功",
        type: "bar",
        data: c.success || [],
        color: CHART_SUCCESS,
        barMaxWidth: 16,
        itemStyle: { borderRadius: [4, 4, 0, 0] },
        animationDelay: (idx) => idx * 40,
      },
      {
        name: "任务失败",
        type: "bar",
        data: c.failed || [],
        color: CHART_FAILED,
        barMaxWidth: 16,
        itemStyle: { borderRadius: [4, 4, 0, 0] },
        animationDelay: (idx) => idx * 40 + 60,
      },
    ],
    animationDelayUpdate: (idx) => idx * 30,
  }
}

const { container } = useECharts(buildOption, () => props.chart)
</script>

<template>
  <div ref="container" class="trend-bar-chart"></div>
</template>

<style scoped>
.trend-bar-chart {
  width: 100%;
  flex: 1;
  min-height: 200px;
}
</style>
