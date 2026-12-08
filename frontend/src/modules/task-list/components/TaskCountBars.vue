<script setup lang="ts">
import AppCard from "@/shared/components/AppCard.vue"
import { useECharts } from "@/shared/composables/useECharts"
import {
  CHART_AXIS_LINE,
  CHART_AXIS_TEXT,
  CHART_INK,
  CHART_SPLIT_LINE,
  type OutcomeSlice,
} from "../helpers/task-stats"

const props = defineProps<{
  title: string
  caption: string
  items: OutcomeSlice[]
  tilt: number
}>()

interface BarLabelParams {
  value?: number
}

function buildOption() {
  return {
    animation: true,
    animationDuration: 700,
    animationEasing: "cubicOut",
    grid: { top: 28, right: 8, bottom: 4, left: 4, containLabel: true },
    xAxis: {
      type: "category",
      data: props.items.map((item) => item.label),
      axisLine: { lineStyle: { color: CHART_AXIS_LINE } },
      axisTick: { show: false },
      axisLabel: { color: CHART_AXIS_TEXT, fontWeight: 600, interval: 0 },
    },
    yAxis: {
      type: "value",
      minInterval: 1,
      splitLine: { lineStyle: { color: CHART_SPLIT_LINE } },
      axisLabel: { color: CHART_AXIS_TEXT },
    },
    series: [
      {
        type: "bar",
        barMaxWidth: 22,
        data: props.items.map((item) => ({
          value: item.value,
          itemStyle: { color: item.color, borderRadius: [4, 4, 0, 0] },
        })),
        label: {
          show: true,
          position: "top",
          color: CHART_INK,
          fontWeight: 700,
          formatter: (params: BarLabelParams) => String(params.value ?? 0),
        },
      },
    ],
  }
}

const { container } = useECharts(buildOption, () => [props.items])
</script>

<template>
  <AppCard class="count-bars" tone="var(--c-ai)" :tilt="tilt">
    <h4 class="count-bars__title">{{ title }}</h4>
    <p class="count-bars__caption">{{ caption }}</p>
    <div ref="container" class="count-bars__chart"></div>
  </AppCard>
</template>

<style scoped>
.count-bars {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
}
.count-bars__title {
  margin: 0;
  font-size: var(--app-size-sm);
  font-weight: var(--app-font-weight-heavy);
  color: var(--app-text-primary);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
.count-bars__caption {
  margin: var(--app-space-2) 0 var(--app-space-xs);
  font-size: var(--app-size-xs);
  line-height: var(--app-line-height-tight);
  color: var(--app-text-secondary);
}
.count-bars__chart {
  width: 100%;
  flex: 1 1 auto;
  min-height: var(--px-120);
}
</style>
