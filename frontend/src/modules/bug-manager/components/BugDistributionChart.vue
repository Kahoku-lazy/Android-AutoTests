<script setup lang="ts">
import { computed } from "vue"
import type { PropType } from "vue"
import { useECharts } from "@/shared/composables/useECharts"
import { buildDistributionOption } from "../helpers/bugDistribution"
import type { BugOwner, BugSummary } from "../types"

const props = defineProps({
  distribution: { type: Object as PropType<BugSummary>, required: true },
  owners: { type: Array as PropType<BugOwner[]>, default: () => [] },
})

const isEmpty = computed(() => Number(props.distribution?.total || 0) === 0)
const option = computed(() => buildDistributionOption(props.distribution, props.owners))
const { container } = useECharts(
  () => option.value,
  () => [props.distribution, props.owners],
)
</script>

<template>
  <div class="bug-distribution-chart">
    <div
      ref="container"
      class="bug-distribution-chart__canvas"
      role="img"
      aria-label="BUG 状态与类型分布图"
    ></div>
    <div v-if="isEmpty" class="bug-distribution-chart__empty">暂无数据</div>
  </div>
</template>

<style scoped>
.bug-distribution-chart {
  position: relative;
  width: 100%;
  height: var(--bug-chart-height);
}

.bug-distribution-chart__canvas {
  width: 100%;
  height: 100%;
}

.bug-distribution-chart__empty {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  color: var(--app-text-secondary);
  font-size: var(--app-size-sm);
}
</style>
