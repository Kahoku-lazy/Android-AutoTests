export interface CaseBreakdownItem {
  project_id: number
  name: string
  total: number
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

export interface DashboardStats {
  devices: { online: number; total: number }
  cases: { total: number; breakdown: CaseBreakdownItem[] }
  assistants: { total: number }
  workflows: { total: number }
  runs: { active: number; pending: number }

  models: { total: number }

  aiUsage: AiUsage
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

export interface WorkflowProgressItem {
  name: string
  done: number
  running: number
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

export interface ActivityItem {
  type: string
  action: string
  time: string
  status?: string
  detail?: string
  tags?: string[]
}

export interface DashboardRawData {
  devices: { online: number; total: number }
  cases: { total: number; breakdown: CaseBreakdownItem[] }
  assistants?: { total: number }
  workflows?: { total: number }
  runs: { active: number; pending?: number }

  models?: { total: number }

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
    ai_tokens: AiTokenChartRaw
    deepseek_cost?: DeepSeekCostChartRaw

    workflow_progress?: WorkflowProgressItem[]
  }

  recent_activities?: ActivityItem[]
  last_updated: string
  system_status: string
}

export interface CaseProjectCardDisplay {
  name: string
  total: number
  path: string
}
