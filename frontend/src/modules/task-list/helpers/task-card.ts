export function formatTaskDuration(start?: string, end?: string): string {
  if (!start || !end) return "—"
  const ms = Date.parse(end.replace(" ", "T")) - Date.parse(start.replace(" ", "T"))
  if (!Number.isFinite(ms) || ms < 0) return "—"
  const sec = Math.round(ms / 1000)
  if (sec < 60) return `≈ ${sec}s`
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `≈ ${m}m ${s}s`
}

const COST_DECIMALS = 4

export function formatTaskCost(cost?: number): string {
  const value = Number(cost ?? 0)
  const safe = Number.isFinite(value) && value > 0 ? value : 0
  const factor = 10 ** COST_DECIMALS
  const rounded = Math.round(safe * factor) / factor
  return `${rounded.toFixed(COST_DECIMALS)} 元`
}

export function formatTaskCreator(name?: string): string {
  const text = (name || "").trim()
  return text || "—"
}

export function taskCreatedDate(value?: string): string {
  return _splitCreated(value).date
}

export function taskCreatedTime(value?: string): string {
  return _splitCreated(value).time
}

function _splitCreated(value?: string): { date: string; time: string } {
  const text = (value || "").trim()
  if (!text) return { date: "—", time: "" }
  const [date = "", clock = ""] = text.split(/\s+/, 2)
  return { date: date || "—", time: clock.split(".")[0] }
}
