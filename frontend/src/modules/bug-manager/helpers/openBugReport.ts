import type { Router } from "vue-router"
import { reportRoute, reportViewKind } from "@/shared/helpers/report-view"
import { openSandboxedReport } from "@/shared/helpers/report-html"
import { fetchTaskReport } from "@/modules/task-list/api/tasks"
import type { BugTicket } from "../types"

const RUNNING_STATUSES = new Set(["pending", "running"])

export type BugReportAvailability = "available" | "running" | "missing"

export type BugReportResult = "opened" | BugReportAvailability | "error"

export function bugReportAvailability(bug: BugTicket): BugReportAvailability {
  if (bug.report_run && bug.report_name) return "available"
  return RUNNING_STATUSES.has(bug.task_status) ? "running" : "missing"
}

export async function openBugReport(bug: BugTicket, router: Router): Promise<BugReportResult> {
  const availability = bugReportAvailability(bug)
  if (availability !== "available") return availability
  const { report_run: run, report_name: name } = bug
  if (!run || !name) return "missing"
  try {
    if (reportViewKind(name, bug.view_kind) === "document") {
      await router.push(reportRoute(run, name))
      return "opened"
    }
    const content = await fetchTaskReport(run, name)
    if (!content) return "missing"
    openSandboxedReport(content)
    return "opened"
  } catch {
    return "error"
  }
}
