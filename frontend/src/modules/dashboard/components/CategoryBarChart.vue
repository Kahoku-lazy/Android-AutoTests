<script setup lang="ts">
import { computed, watch } from "vue"
import { useECharts } from "@/shared/composables/useECharts"
import { buildCategoryBarOption } from "../helpers/categoryBar"

const props = withDefaults(
  defineProps<{
    labels: string[]
    values: number[]
    seriesName?: string
    unit?: string
    color?: string
  }>(),
  {
    labels: () => [],
    values: () => [],
    seriesName: "数量",
    unit: "",
    color: "",
  },
)

const emit = defineEmits<{ select: [index: number] }>()

const chartLabel = computed(() => {
  const rows = props.labels.map(
    (label, index) => `${label} ${props.values[index] ?? 0}${props.unit}`,
  )
  return `${props.seriesName}柱状图：${rows.join("，")}`
})

function buildOption() {
  return buildCategoryBarOption({
    labels: props.labels,
    values: props.values,
    seriesName: props.seriesName,
    unit: props.unit,
    color: props.color,
  })
}

const { container, chart } = useECharts(buildOption, () => [
  props.labels,
  props.values,
  props.seriesName,
  props.unit,
  props.color,
])

watch(chart, (instance) => {
  if (!instance) return
  instance.off("click")
  instance.on("click", (params: { dataIndex?: number }) => {
    const index = params?.dataIndex
    if (typeof index === "number" && index >= 0) emit("select", index)
  })
})
</script>

<template>
  <div ref="container" class="category-bar-chart" role="img" :aria-label="chartLabel"></div>
</template>

<style scoped>
.category-bar-chart {
  width: 100%;
  flex: 1;
  min-height: var(--px-200);
}
</style>
