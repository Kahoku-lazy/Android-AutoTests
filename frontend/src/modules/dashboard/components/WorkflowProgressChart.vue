<script setup lang="ts">
import { computed } from "vue"
import { useECharts } from "@/shared/composables/useECharts"
import type { WorkflowProgressItem } from "@/shared/types/dashboard"
import { buildWorkflowProgressOption } from "../helpers/workflowProgress"

const props = withDefaults(defineProps<{ items?: WorkflowProgressItem[] }>(), {
  items: () => [],
})

const chartLabel = computed(() => {
  const rows = props.items.map((item) => `${item.name} 已完成 ${item.done}，进行中 ${item.running}`)
  return `工作流任务进度：${rows.join("；")}`
})

function buildOption() {
  return buildWorkflowProgressOption(props.items)
}

const { container } = useECharts(buildOption, () => [props.items])
</script>

<template>
  <div ref="container" class="workflow-progress-chart" role="img" :aria-label="chartLabel"></div>
</template>

<style scoped>
.workflow-progress-chart {
  width: 100%;
  min-height: var(--px-220);
}
</style>
