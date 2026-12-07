import type { Router } from "vue-router"
import { reportRoute, reportViewKind } from "@/shared/helpers/report-view"
import { fetchTaskReport } from "@/modules/task-list/api/tasks"
import type { BugTicket } from "../types"

const BLOB_REVOKE_MS = 60_000

const RUNNING_STATUSES = new Set(["pending", "running"])

export type BugReportResult = "opened" | "missing" | "running" | "error"

export function bugReportState(bug: BugTicket): BugReportResult {
  if (bug.report_run && bug.report_name) return "opened"
  return RUNNING_STATUSES.has(bug.task_status) ? "running" : "missing"
}

export async function openBugReport(bug: BugTicket, router: Router): Promise<BugReportResult> {
  const state = bugReportState(bug)
  if (state !== "opened") return state
  const run = bug.report_run as string
  const name = bug.report_name as string
  try {
    if (reportViewKind(name, bug.view_kind) === "document") {
      await router.push(reportRoute(run, name))
      return "opened"
    }
    const content = await fetchTaskReport(run, name)
    if (!content) return "missing"
    const url = URL.createObjectURL(new Blob([content], { type: "text/html" }))
    window.open(url, "_blank", "noopener")
    window.setTimeout(() => URL.revokeObjectURL(url), BLOB_REVOKE_MS)
    return "opened"
  } catch {
    return "error"
  }
}
