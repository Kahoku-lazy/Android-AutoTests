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
  <div v-if="isEmpty" class="bug-distribution-chart bug-distribution-chart--empty">暂无数据</div>
  <div
    v-else
    ref="container"
    class="bug-distribution-chart"
    role="img"
    aria-label="BUG 状态与类型分布图"
  ></div>
</template>

<style scoped>
.bug-distribution-chart {
  width: 100%;
  height: 320px;
}

.bug-distribution-chart--empty {
  display: grid;
  place-items: center;
  color: var(--app-text-secondary);
  font-size: var(--app-size-sm);
}
</style>
