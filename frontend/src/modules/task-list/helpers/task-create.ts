export interface TaskCreateInput {
  workflowId: number | null
  source: "yaml" | "platform"
  yamlName: string
  caseCount: number
  serial: string
}

export function taskCreateError(input: TaskCreateInput, kind = "ui_automation"): string {
  if (!input.workflowId) return "先选一条工作流"
  if (kind !== "ui_automation") return ""
  if (input.source === "platform") {
    if (input.caseCount < 1) return "先选择自动化用例"
  } else if (!input.yamlName.trim()) {
    return "先上传一份里程碑 YAML"
  }
  if (!input.serial.trim()) return "先选择设备"
  return ""
}
