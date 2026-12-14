import { formatMonthDayTime } from "@/shared/helpers/datetime"
import type { ReportRow } from "../types"

export function reportRowKey(row: ReportRow): string {
  return row.source === "sop"
    ? `sop:${row.report_run}:${row.report_name}`
    : `agent:${row.thread_id}:${row.report_id}`
}

export function assistantLabel(row: ReportRow): string {
  return row.source === "sop"
    ? row.task_title || "—"
    : row.assistant_name || row.assistant_id || "—"
}

export function caseLabel(row: ReportRow): string {
  if (row.source === "sop") {
    return row.case_label || (row.task_id ? `#${row.task_id}` : "—")
  }
  return row.assistant_id || "—"
}

export function relationLabel(row: ReportRow): string {
  return row.source === "sop" ? `#${row.task_id}` : row.thread_id
}

export function reportMoment(row: ReportRow): string {
  return row.source === "sop" ? row.finished_at || row.started_at : row.created_at
}

export function verdictLabel(row: ReportRow): string {
  if (row.source !== "sop" || !row.verdict) return ""
  return row.verdict === "pass" ? "PASS" : "FAIL"
}

export function formatReportTime(iso: string): string {
  if (!iso) return "—"
  return formatMonthDayTime(iso) ?? iso
}
