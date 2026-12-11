const ORCHESTRATION_LABELS: Record<string, string> = {
  sop: "SOP",
  goal: "目标",
  team: "团队",
}

export function orchestrationLabel(value: string): string {
  return ORCHESTRATION_LABELS[value] || "—"
}
