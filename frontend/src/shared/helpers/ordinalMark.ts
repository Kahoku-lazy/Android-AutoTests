export const ORDINAL_GLYPHS: Record<string, string> = {
  "0": "M13.5 4 C7 4 4 9.5 4 15.5 C4 22 7.5 27 13 27 C18.5 27 21.5 21.5 21.5 15.5 C21.5 9 18.5 4 13.5 4 Z",
  "1": "M9 10 L13.5 4.5 L13.5 27.5 M8 27.5 L19 27.5",
  "2": "M4.5 9.5 C4.5 5 8.5 3.5 12.5 3.5 C17 3.5 20 6.5 20 10.5 C20 13.5 17 16.5 12 20 L4.5 27.5 L21 27.5",
  "3": "M4.5 4.5 L20.5 4.5 L12.5 13 C17.5 13 21 16 21 20.5 C21 25.5 16.5 28.5 11 28.5 C7.5 28.5 4.5 26.5 4 23.5",
  "4": "M16.5 27.5 L16.5 4 L4 19 L21 19",
  "5": "M20 4.5 L6.5 4.5 L6 14.5 C9 12.5 15.5 12 19 15 C22 18 21.5 23.5 18 26.5 C15 29 9.5 29 5.5 26",
  "6": "M18.5 4 C11 4.5 5.5 10 5.5 18.5 C5.5 25 9.5 28.5 13.5 28.5 C18 28.5 20.5 25 20.5 21 C20.5 17.5 18 14.5 14 14.5 C10 14.5 7 16.5 5.5 19.5",
  "7": "M4.5 4.5 L21 4.5 L10.5 28",
  "8":
    "M13 14.5 C8.5 14.5 5.5 11.5 5.5 8.5 C5.5 5 9 3.5 13 3.5 C17 3.5 20.5 5.5 20.5 9 " +
    "C20.5 12 17 14.5 13 14.5 C8 14.5 4.5 17 4.5 21 C4.5 25.5 8.5 28.5 13 28.5 " +
    "C17.5 28.5 21.5 25.5 21.5 21 C21.5 17 18 14.5 13 14.5",
  "9": "M7 27.5 C14 27 18.5 21.5 18.5 13.5 C18.5 7.5 15.5 3.5 11.5 3.5 C7.5 3.5 4.5 6.5 4.5 10.5 C4.5 14 7 17 11 17 C15.5 17 18.5 14 18.5 10",
}

export interface OrdinalDigit {
  glyph: string
  transform: string
  isRed: boolean
}

export function ordinalNumber(value: number): string {
  const safe = Number.isFinite(value) ? Math.round(value) : 1
  return String(Math.min(Math.max(safe, 1), 99)).padStart(2, "0")
}

export function ordinalDigits(value: number): OrdinalDigit[] {
  return [...ordinalNumber(value)].map((digit, slot) => ({
    glyph: ORDINAL_GLYPHS[digit],
    transform: `translate(${3 + slot * 24} 3) rotate(${slot === 0 ? -2.6 : 1.8} 10 15)`,
    isRed: slot === 0,
  }))
}
