import type { ReportViewKind } from "@/shared/helpers/report-view"

export type { ReportViewKind }

export type ReportSource = "sop" | "agent"

export type ReportPart = "meta" | "report" | "trace" | "events" | "raw"

export interface SopReportRow {
  source: "sop"
  report_run: string
  report_name: string
  view_kind: ReportViewKind
  task_id: number
  task_title: string
  case_label: string
  device: string
  status: string
  verdict?: "pass" | "fail"
  started_at: string
  finished_at: string
  duration: string
}

export interface AgentReportRow {
  source: "agent"
  assistant_id: string
  assistant_name: string
  thread_id: string
  report_id: string
  view_kind: ReportViewKind
  summary: string
  created_at: string
}

export type ReportRow = SopReportRow | AgentReportRow

export interface ReportSummary {
  total_reports: number
  sop_reports: number
  agent_reports: number
}

export interface ReportListData {
  summary: ReportSummary
  total: number
  items: ReportRow[]
}

export interface ReportDeleteItem {
  source: "sop" | "agent"
  run?: string
  name?: string
  task_id?: number
  assistant_id?: string
  thread_id?: string
  report_id?: string
}

export interface ReportDeleteResult {
  deleted: number
  failed: number
}

export interface ReportMeta {
  task: string
  title: string
  verdict: string
  ok: boolean
  cost_s: number
  generated_at: string
  source: string
}

export interface ReportTokens {
  input: number
  output: number
  cache_hit: number
  total: number
}

export interface ReportSummaryData {
  cost_s: number
  tool_calls: number
  failed: number
  screenshots: number
  tokens: ReportTokens
  by_tool: [string, number][]
}

export interface ReportCheck {
  subject: string
  description: string
  passed?: boolean
  attempts?: number
  message?: string
  state?: ReportStepState
}

export type ReportStepState = "passed" | "failed" | "unrun" | "running"

export interface ReportImage {
  key: string
  media_type: string
}

export interface ReportStep {
  index: number
  tool: string
  phase?: string
  role?: string
  agent?: string
  state?: string
  input: string
  output: string
  note?: string
  images: ReportImage[]
  span_ms?: number
  round?: number
  sop_step?: string
  sop_attempt?: number
}

export type ReportItemKind = "tool" | "text" | "thinking" | "hint" | "misc"

export interface ReportItem {
  kind: ReportItemKind
  step?: number
  text?: string
  type?: string
  raw?: string
}

export interface ReportBlock {
  role: string
  label: string
  agent: string
  attempt?: number
  items: ReportItem[]
}

export interface ReportPhase {
  name: string
  count: number
  roles: number
  model_ms?: number
  tool_ms?: number
  attempt?: number
  passed?: boolean
  state?: ReportStepState
  blocks: ReportBlock[]
}

export interface ReportSpan {
  kind: "model" | "tool"
  name: string
  round: number
  start_ms: number
  end_ms: number
  state: string
  step: number
}

export interface ReportCaseInfo {
  case_label: string
  task_title: string
  orchestration: string
  workflow_kind: string
  device: string
}

export interface ReportMetaPart {
  schema: string
  meta: ReportMeta
  summary: ReportSummaryData
  checks: ReportCheck[]
  media: { dir: string }
  events_digest: { total: number; by_type: Record<string, number> }
  parts: Record<string, boolean>
  case?: ReportCaseInfo
}

export interface ReportReportPart {
  phases: ReportPhase[]
  steps: ReportStep[]
}

export interface ReportTracePart {
  spans: ReportSpan[]
  steps: ReportStep[]
}

export interface ReportEventsPart {
  items: Record<string, unknown>[]
  cursor: string
  limit: number
}

export interface ReportRawPart {
  document: string
  record?: string
  aligned?: string
  legacy?: string
}

export type ReportDocumentData =
  ReportMetaPart | ReportReportPart | ReportTracePart | ReportEventsPart | ReportRawPart
