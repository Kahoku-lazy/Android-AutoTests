export interface ValueParts {
  num: string
  unit: string
}

export function tokenParts(value: number): ValueParts {
  if (value >= 999_995_000) return { num: (value / 1_000_000_000).toFixed(2), unit: "B" }
  if (value >= 999_950) return { num: (value / 1_000_000).toFixed(2), unit: "M" }
  if (value >= 1_000) return { num: (value / 1_000).toFixed(1), unit: "K" }
  return { num: String(value), unit: "" }
}

export function formatToken(value: number): string {
  const parts = tokenParts(value)
  return `${parts.num}${parts.unit}`
}
