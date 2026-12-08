import { computed, onMounted, type ComputedRef } from "vue"

import { useDashboardStats, type UseDashboardStatsReturn } from "./composables/useDashboardStats"

import { useDashboardAutoRefresh } from "./composables/useDashboardAutoRefresh"

import type { CaseProjectCardDisplay } from "@/shared/types/dashboard"

export const PAGE_HEADER = {
  title: "仪表盘",

  icon: "layout-dashboard" as const,

  iconGradient:
    "linear-gradient(135deg, var(--color-yellow-70-s96-fill-ui), var(--color-orange-63-s84-fill-ui))",
}

export interface DashboardViewState extends UseDashboardStatsReturn {
  PAGE_HEADER: typeof PAGE_HEADER

  caseProjectCards: ComputedRef<CaseProjectCardDisplay[]>
}

export function useDashboardView(): DashboardViewState {
  const statsComposable = useDashboardStats()

  const caseProjectCards = computed<CaseProjectCardDisplay[]>(() =>
    (statsComposable.stats.value.cases.breakdown ?? []).map((row) => ({
      name: row.name,

      total: row.total,

      path: `/cases/projects/${row.project_id}`,
    })),
  )

  onMounted(() => {
    statsComposable.loadData()
  })

  useDashboardAutoRefresh(statsComposable.refreshSilently)

  return {
    ...statsComposable,

    PAGE_HEADER,

    caseProjectCards,
  }
}
