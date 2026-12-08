<script setup lang="ts">
import { computed } from "vue"
import { formatSignificant } from "@/shared/animations"
import { CARD_FONT_SIZE_LG } from "@/shared/helpers/chartFont"
import { useECharts } from "@/shared/composables/useECharts"
import type { ModelDailySeries } from "@/shared/types/dashboard"
import { buildModelTooltip, COST_SERIES, compactNumber } from "../helpers/modelLineTooltip"
import {
  CHART_COST_LINE,
  CHART_INK,
  CHART_SERIES,
  chartAxisLabel,
  chartAxisLine,
  chartBase,
  chartLegend,
  chartSplitLine,
  chartTextStyle,
  chartTooltip,
} from "../helpers/chartTheme"

const props = withDefaults(
  defineProps<{
    labels: string[]
    series: ModelDailySeries[]
    unit?: string
    stack?: boolean
    cost?: number[]
  }>(),
  {
    labels: () => [],
    series: () => [],
    unit: "元",
    stack: false,
    cost: () => [],
  },
)

const chartLabel = computed(() => {
  const rows = props.series.map((item) => {
    const total = item.tokens.reduce((sum, value) => sum + value, 0)
    return `${item.name} ${compactNumber(total)} token`
  })
  const cost = props.cost.reduce((sum, value) => sum + value, 0)
  return `近 7 天每日用量与费用：${rows.join("；")}；费用合计 ${formatSignificant(cost, 3)} ${props.unit}`
})

function tokenSeries() {
  return props.series.map((item, index) => {
    const color = CHART_SERIES[index % CHART_SERIES.length]
    if (props.stack) {
      return {
        name: item.name,
        type: "bar",
        stack: "token",
        barMaxWidth: 38,
        data: item.tokens,
        color,
        yAxisIndex: 0,
        itemStyle: { color, borderColor: CHART_INK, borderWidth: 1 },
      }
    }
    return {
      name: item.name,
      type: "line",
      smooth: 0.25,
      symbol: "circle",
      symbolSize: 6,
      data: item.tokens,
      color,
      yAxisIndex: 0,
      lineStyle: { width: 3 },
    }
  })
}

function costSeries() {
  if (!props.cost.length) return []
  return [
    {
      name: COST_SERIES,
      type: "line",
      yAxisIndex: 1,
      data: props.cost,
      color: CHART_COST_LINE,
      symbol: "circle",
      symbolSize: 6,
      z: 6,
      lineStyle: { width: 2.4, type: "dashed", color: CHART_COST_LINE },
      itemStyle: { color: CHART_COST_LINE, borderColor: CHART_COST_LINE },
    },
  ]
}

function buildOption() {
  const hasCost = props.cost.length > 0
  const tokenAxis = {
    type: "value",
    splitLine: chartSplitLine(),
    axisLabel: chartAxisLabel({ formatter: compactNumber }),
  }
  const costAxis = {
    type: "value",
    splitLine: { show: false },
    axisLabel: chartAxisLabel({ formatter: (value: number) => formatSignificant(value, 3) }),
  }

  return {
    ...chartBase(),
    tooltip: chartTooltip({
      formatter: (params: Parameters<typeof buildModelTooltip>[0]) =>
        buildModelTooltip(params, {
          labels: props.labels,
          series: props.series,
          cost: props.cost,
          unit: props.unit,
        }),
    }),
    legend: chartLegend({
      type: "scroll",
      textStyle: {
        ...chartTextStyle(),
        color: CHART_INK,
        fontWeight: 700,
        fontSize: CARD_FONT_SIZE_LG,
      },
    }),
    xAxis: {
      type: "category",
      data: props.labels,
      axisTick: { show: false },
      axisLine: chartAxisLine(),
      axisLabel: chartAxisLabel({ fontWeight: 600 }),
    },
    yAxis: hasCost ? [tokenAxis, costAxis] : tokenAxis,
    series: [...tokenSeries(), ...costSeries()],
  }
}

const { container } = useECharts(buildOption, () => [
  props.labels,
  props.series,
  props.unit,
  props.stack,
  props.cost,
])
</script>

<template>
  <div ref="container" class="model-line-chart" role="img" :aria-label="chartLabel"></div>
</template>

<style scoped>
.model-line-chart {
  width: 100%;
  flex: 1;
  min-height: var(--px-220);
}
</style>
