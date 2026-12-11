import { describe, expect, it } from "vitest"
import { formatDuration } from "@/shared/helpers/duration"

describe("formatDuration", () => {
  it("分三档给出时长", () => {
    expect(formatDuration(45_000)).toBe("45s")
    expect(formatDuration(319_000)).toBe("5min19s")
    expect(formatDuration(5_420_000)).toBe("1h30min20s")
  })

  it("零值给 0s", () => {
    expect(formatDuration(0)).toBe("0s")
    expect(formatDuration(200)).toBe("0s")
  })

  it("毫秒进位到秒", () => {
    expect(formatDuration(999)).toBe("1s")
    expect(formatDuration(59_600)).toBe("1min0s")
  })

  it("非法值返回空串", () => {
    expect(formatDuration(Number.NaN)).toBe("")
    expect(formatDuration(-1)).toBe("")
  })
})
