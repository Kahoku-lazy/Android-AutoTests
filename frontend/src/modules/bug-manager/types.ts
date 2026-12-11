export type BugCategory = "ui_automation" | "case_authoring" | "requirement_breakdown"
export type BugStatus = "open" | "resolved" | "ignored"

export interface BugSummary {
  total: number
  ui_automation: number
  case_authoring: number
  requirement_breakdown: number
  open: number
  resolved: number
  ignored: number
}

export interface BugFailureStep {
  seq: number
  name: string
  expected: string
  actual: string
  attempts: number
  kind: string
}

export interface BugTicket {
  id: number
  bug_no: string
  category: BugCategory
  category_label: string
  title: string
  status: BugStatus
  status_label: string
  task_id: number
  task_title: string
  case_label?: string
  case_rows?: { project: string; id: string; title: string }[]
  task_kind: string
  task_status: string
  created_by: string
  created_by_name?: string
  created_at: string
  updated_at: string
  resolved_at: string
  detail?: string
  detail_preview?: string
  failure_steps?: BugFailureStep[]
  report_run?: string
  report_name?: string
  view_kind?: string
}

export interface BugOwner {
  name: string
  count: number
}

export interface BugListData {
  summary: BugSummary
  distribution: BugSummary
  owners: BugOwner[]
  total: number
  items: BugTicket[]
  truncated: boolean
}

export interface BugSyncResult {
  scanned: number
  created: number
  updated: number
  skipped: number
}

export interface BugClearResult {
  deleted: number
}
