import { ref, type Ref } from "vue"
import { fetchDashboardStats } from "../api"
import type {
  DashboardStats,
  ActivityItem,
  DashboardRawData,
  AiUsage,
  AiUsageMetric,
  AiTokenChart,
  WorkflowProgressItem,
} from "@/shared/types/dashboard"

export interface UseDashboardStatsReturn {
  loading: Ref<boolean>
  refreshing: Ref<boolean>
  error: Ref<string | null>
  stats: Ref<DashboardStats>
  aiTokenChart: Ref<AiTokenChart>
  workflowProgress: Ref<WorkflowProgressItem[]>
  activities: Ref<ActivityItem[]>
  loadData: () => Promise<void>
  refreshData: () => Promise<void>
  refreshSilently: () => Promise<void>
}

const zeroMetric = (): AiUsageMetric => ({ today: 0, total: 0 })
const toMetric = (m?: AiUsageMetric): AiUsageMetric => m ?? zeroMetric()

const DEFAULT_AI_USAGE: AiUsage = {
  taskCount: zeroMetric(),
  inputTokens: zeroMetric(),
  outputTokens: zeroMetric(),
  totalTokens: zeroMetric(),
  cacheHitTokens: zeroMetric(),
  cacheHitRate: zeroMetric(),
  avgTokensPerTask: zeroMetric(),
  deepseekCost: zeroMetric(),
  unpricedTokens: zeroMetric(),
  displayFx: { date: "2026-11-17", usdCny: "6.7132" },
}

const DEFAULT_STATS: DashboardStats = {
  devices: { online: 0, total: 0 },
  cases: { total: 0, breakdown: [] },
  assistants: { total: 0 },
  workflows: { total: 0 },
  runs: { active: 0, pending: 0 },
  models: { total: 0 },
  aiUsage: DEFAULT_AI_USAGE,
}

const DEFAULT_AI_TOKEN_CHART: AiTokenChart = {
  labels: [],
  totalTokens: [],
  cacheTokens: [],
  byModel: [],
}

interface MappedData {
  stats: DashboardStats
  aiTokenChart: AiTokenChart
  workflowProgress: WorkflowProgressItem[]
  activities: ActivityItem[]
}

export function mapStatsResponse(raw: DashboardRawData): MappedData {
  return {
    stats: {
      devices: {
        online: raw.devices?.online ?? 0,
        total: raw.devices?.total ?? 0,
      },
      cases: {
        total: raw.cases?.total ?? 0,
        breakdown: raw.cases?.breakdown ?? [],
      },
      assistants: { total: raw.assistants?.total ?? 0 },
      workflows: { total: raw.workflows?.total ?? 0 },
      runs: {
        active: raw.runs?.active ?? 0,
        pending: raw.runs?.pending ?? 0,
      },
      models: { total: raw.models?.total ?? 0 },
      aiUsage: {
        taskCount: toMetric(raw.ai_usage?.task_count),
        inputTokens: toMetric(raw.ai_usage?.input_tokens),
        outputTokens: toMetric(raw.ai_usage?.output_tokens),
        totalTokens: toMetric(raw.ai_usage?.total_tokens),
        cacheHitTokens: toMetric(raw.ai_usage?.cache_hit_tokens),
        cacheHitRate: toMetric(raw.ai_usage?.cache_hit_rate),
        avgTokensPerTask: toMetric(raw.ai_usage?.avg_tokens_per_task),
        deepseekCost: toMetric(raw.ai_usage?.deepseek_cost),
        unpricedTokens: toMetric(raw.ai_usage?.unpriced_tokens),
        displayFx: {
          date: raw.ai_usage?.display_fx?.date ?? "2026-11-17",
          usdCny: raw.ai_usage?.display_fx?.usd_cny ?? "6.7132",
        },
      },
    },
    aiTokenChart: {
      labels: raw.charts?.ai_tokens?.labels ?? [],
      totalTokens: raw.charts?.ai_tokens?.total_tokens ?? [],
      cacheTokens: raw.charts?.ai_tokens?.cache_tokens ?? [],
      byModel: raw.charts?.ai_tokens?.by_model ?? [],
    },
    workflowProgress: raw.charts?.workflow_progress ?? [],
    activities: raw.recent_activities ?? [],
  }
}

export function useDashboardStats(): UseDashboardStatsReturn {
  const loading = ref(true)
  const refreshing = ref(false)
  const error = ref<string | null>(null)

  const stats = ref<DashboardStats>({ ...DEFAULT_STATS })
  const aiTokenChart = ref<AiTokenChart>({ ...DEFAULT_AI_TOKEN_CHART })
  const workflowProgress = ref<WorkflowProgressItem[]>([])
  const activities = ref<ActivityItem[]>([])

  let lastSignature = ""

  let lastEtag = ""

  let silentInFlight = false

  async function _fetchAndMap(
    setLoadingFlag: (v: boolean) => void,
    options: { silent?: boolean } = {},
  ) {
    const silent = options.silent === true
    if (!silent) setLoadingFlag(true)
    if (!silent) error.value = null
    try {
      let statsRes
      try {
        statsRes = await fetchDashboardStats(lastEtag || undefined)
      } catch {
        if (!silent) error.value = "统计数据加载失败，请检查网络连接"
        return
      }
      if (statsRes.status === 304) return

      const body = statsRes.data
      const mapped = body?.status && body.data ? mapStatsResponse(body.data) : null
      if (!mapped) {
        if (!silent) error.value = body?.message || "统计数据加载失败，请检查网络连接"
        return
      }

      lastEtag = statsRes.headers?.etag ?? lastEtag

      const signature = JSON.stringify({
        stats: mapped.stats,
        aiTokenChart: mapped.aiTokenChart,
        activities: mapped.activities,
        workflowProgress: mapped.workflowProgress,
      })
      const unchanged = signature === lastSignature
      lastSignature = signature
      if (silent && unchanged) return

      stats.value = mapped.stats
      aiTokenChart.value = mapped.aiTokenChart
      workflowProgress.value = mapped.workflowProgress
      activities.value = mapped.activities
      error.value = null
    } catch {
      if (!silent) error.value = "仪表盘数据加载失败，请稍后重试"
    } finally {
      if (!silent) setLoadingFlag(false)
    }
  }

  async function loadData() {
    await _fetchAndMap((v) => {
      loading.value = v
    })
  }

  async function refreshData() {
    await _fetchAndMap((v) => {
      refreshing.value = v
    })
  }

  async function refreshSilently() {
    if (silentInFlight) return
    silentInFlight = true
    try {
      await _fetchAndMap(() => {}, { silent: true })
    } finally {
      silentInFlight = false
    }
  }

  return {
    loading,
    refreshing,
    error,
    stats,
    aiTokenChart,
    workflowProgress,
    activities,
    loadData,
    refreshData,
    refreshSilently,
  }
}
