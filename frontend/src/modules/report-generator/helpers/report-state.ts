import type { ReportStepState } from "../types"

export function stepStateText(
  state: ReportStepState | undefined,
  attempts: number | undefined,
): string {
  if (!state) return ""
  if (state === "unrun") return "未执行"
  if (state === "running") return "执行中"
  const count = Number(attempts ?? 0)
  const tail = state === "passed" ? "通过" : "未通过"
  return count > 1 ? `第 ${count} 次尝试${tail}` : tail
}
