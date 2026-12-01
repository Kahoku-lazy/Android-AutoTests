export interface CaseBreakdownItem {
  project_id: number
  name: string
  total: number

  enabled?: number
}

export interface AiUsageMetric {
  today: number
  total: number
}

export interface AiUsage {
  taskCount: AiUsageMetric
  inputTokens: AiUsageMetric
  outputTokens: AiUsageMetric
  totalTokens: AiUsageMetric
  cacheHitTokens: AiUsageMetric
  cacheHitRate: AiUsageMetric
  avgTokensPerTask: AiUsageMetric
  deepseekCost: AiUsageMetric
  unpricedTokens: AiUsageMetric
  displayFx: { date: string; usdCny: string }
}

export interface OpsCounts {
  users: number
  models: number
}

export interface DashboardStats {
  devices: { online: number; total: number }
  cases: { total: number; enabled: number; breakdown: CaseBreakdownItem[] }
  assistants: { total: number }
  workflows: { total: number }
  runs: { active: number; pending: number }

  ops: OpsCounts | null
  aiUsage: AiUsage
}

export interface ExecutionChart {
  labels: string[]
  success: number[]
  failed: number[]
}

export interface ModelDailySeries {
  name: string
  tokens: number[]
  cost: number[]
}

export interface AiTokenChart {
  labels: string[]
  totalTokens: number[]
  cacheTokens: number[]
  byModel: ModelDailySeries[]
}

export interface TodayUsageCurrent {
  hour: number
  tokens: number
  cost: number
}

export interface TodayUsageChart {
  tokens: (number | null)[]
  cost: (number | null)[]
  current: TodayUsageCurrent | null
}

export interface TodayUsageChartRaw {
  tokens: (number | null)[]
  cost: (number | null)[]
  current?: TodayUsageCurrent | null
}

export interface ModelDailySeriesRaw {
  name: string
  tokens: number[]
  cost: number[]
}

export interface AiTokenChartRaw {
  labels: string[]
  total_tokens: number[]
  cache_tokens: number[]
  by_model?: ModelDailySeriesRaw[]
}

export interface DeepSeekCostChartRaw {
  labels: string[]
  cost: number[]
}

export interface ExecutionSummary {
  passed: number
  failed: number
}

export interface RecentTask {
  id?: string | number
  task_id?: string
  run_id?: string
  status: string
  title?: string
  case_label?: string
  timestamp?: string
  time?: string
}

export interface ActivityItem {
  type: string
  action: string
  time: string
  detail?: string
  tags?: string[]
}

export interface DashboardRawData {
  devices: { online: number; total: number }
  cases: { total: number; enabled: number; breakdown: CaseBreakdownItem[] }
  assistants?: { total: number }
  workflows?: { total: number }
  runs: { active: number; pending?: number }

  ops?: { users: number; models: number }
  ai_usage: {
    task_count: AiUsageMetric
    input_tokens: AiUsageMetric
    output_tokens: AiUsageMetric
    total_tokens: AiUsageMetric
    cache_hit_tokens: AiUsageMetric
    cache_hit_rate: AiUsageMetric
    avg_tokens_per_task: AiUsageMetric
    deepseek_cost: AiUsageMetric
    unpriced_tokens?: AiUsageMetric
    display_fx?: { date: string; usd_cny: string }
  }
  charts: {
    execution: ExecutionChart
    ai_tokens: AiTokenChartRaw
    deepseek_cost?: DeepSeekCostChartRaw

    today_usage?: TodayUsageChartRaw
  }
  execution_summary: ExecutionSummary
  recent_tasks: RecentTask[]
  recent_activities?: ActivityItem[]
  last_updated: string
  system_status: string
}

export interface CaseProjectCardDisplay {
  projectId: number
  name: string
  total: number
  color: string
  path: string
}
