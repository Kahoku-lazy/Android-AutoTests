<script setup lang="ts">
import { computed } from "vue"
import KpiCard from "@/shared/components/KpiCard.vue"
import SkeletonCard from "@/shared/components/patterns/SkeletonCard.vue"
import { activeCount, executedCount, invalidCount, successRateText } from "../helpers/task-stats"
import type { TaskStats } from "@/shared/types/ai"

const props = defineProps<{
  stats: TaskStats | null
  loading: boolean
}>()

const TILTS = [-0.8, 0.6, -0.5, 0.7, -0.6]

type Shape = "diamond" | "triangle" | "square" | "circle"

interface StatCard {
  key: string
  label: string
  value: string | number
  note: string
  color: string
  shape: Shape
  tilt: number
}

const cards = computed<StatCard[]>(() => {
  const stats = props.stats
  const success = stats?.success ?? 0
  const failed = stats?.failed ?? 0
  const running = stats?.running ?? 0
  const pending = stats?.pending ?? 0
  const cancelled = stats?.cancelled ?? 0
  const interrupted = stats?.interrupted ?? 0

  return [
    {
      key: "total",
      label: "总任务",
      value: stats?.total ?? 0,
      note: "全部任务 · 含运行与失效",
      color: "var(--c-ai)",
      shape: "square",
      tilt: TILTS[0],
    },
    {
      key: "executed",
      label: "执行完成",
      value: executedCount(stats),
      note: `成功 ${success} / 失败 ${failed}`,
      color: "var(--c-device)",
      shape: "circle",
      tilt: TILTS[1],
    },
    {
      key: "rate",
      label: "成功率",
      value: successRateText(stats),
      note: `成功 ${success} / 完成 ${executedCount(stats)}`,
      color: "var(--c-case)",
      shape: "diamond",
      tilt: TILTS[2],
    },
    {
      key: "active",
      label: "执行中",
      value: activeCount(stats),
      note: `执行中 ${running} / 待执行 ${pending}`,
      color: "var(--c-workflow)",
      shape: "triangle",
      tilt: TILTS[3],
    },
    {
      key: "invalid",
      label: "失效任务",
      value: invalidCount(stats),
      note: `取消 ${cancelled} / 中断 ${interrupted}`,
      color: "var(--c-runner)",
      shape: "square",
      tilt: TILTS[4],
    },
  ]
})
</script>

<template>
  <div class="task-stats">
    <template v-if="loading && !stats">
      <SkeletonCard v-for="index in 5" :key="index" />
    </template>
    <template v-else>
      <KpiCard
        v-for="card in cards"
        :key="card.key"
        :label="card.label"
        :value="card.value"
        :shape="card.shape"
        :color="card.color"
        :tilt="card.tilt"
        skin="flat"
        :clickable="false"
      >
        <p class="task-stats__note">{{ card.note }}</p>
      </KpiCard>
    </template>
  </div>
</template>

<style scoped>
.task-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: var(--app-space-lg);
  padding: var(--app-space-sm) var(--app-space-xs) var(--app-space-md);
  align-items: stretch;
}
.task-stats :deep(.kpi-card__label) {
  font-size: var(--app-size-lg);
  font-weight: var(--app-font-weight-bold);
  font-synthesis: weight;
}
.task-stats__note {
  margin: var(--app-space-xs) 0 0;
  font-size: var(--app-size-md);
  line-height: var(--app-line-height-tight);
  color: var(--app-text-secondary);
}
</style>
