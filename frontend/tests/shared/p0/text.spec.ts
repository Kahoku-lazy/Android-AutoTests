import { describe, expect, it } from "vitest"
import { truncateText } from "@/shared/helpers/text"

describe("[P0] truncateText", () => {
  it("空值与短文本原样返回", () => {
    expect(truncateText("", 5)).toBe("")
    expect(truncateText(null, 5)).toBe("")
    expect(truncateText("abc", 5)).toBe("abc")
  })

  it("超出上限按码点截断并追加省略号", () => {
    expect(truncateText("abcdef", 3)).toBe("abc…")
    expect(truncateText("😀😀😀😀", 2)).toBe("😀😀…")
  })

  it("长度等于上限不截断", () => {
    expect(truncateText("abcde", 5)).toBe("abcde")
  })
})
