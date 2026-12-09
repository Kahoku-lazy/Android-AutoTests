export function truncateText(value: string | null | undefined, max: number): string {
  if (!value) return ""
  const chars = Array.from(value)
  return chars.length > max ? `${chars.slice(0, max).join("")}…` : value
}
