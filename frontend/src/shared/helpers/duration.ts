export function formatDuration(ms: number): string {
  if (!Number.isFinite(ms) || ms < 0) return ""
  const total = Math.round(ms / 1000)
  const hours = Math.floor(total / 3600)
  const minutes = Math.floor((total % 3600) / 60)
  const seconds = total % 60
  if (hours) return `${hours}h${minutes}min${seconds}s`
  if (minutes) return `${minutes}min${seconds}s`
  return `${seconds}s`
}
