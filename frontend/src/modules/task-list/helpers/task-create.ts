export interface TaskCreateInput {
  workflowId: number | null
  caseCount: number
  serial: string
}

export function taskCreateError(input: TaskCreateInput, kind = "ui_automation"): string {
  if (!input.workflowId) return "先选一条工作流"
  if (kind !== "ui_automation") return ""
  if (input.caseCount < 1) return "先选择自动化用例"
  if (!input.serial.trim()) return "先选择设备"
  return ""
}
