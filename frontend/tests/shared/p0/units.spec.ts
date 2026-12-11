import { describe, expect, it } from "vitest"
import { formatToken, tokenParts } from "@/shared/helpers/units"

describe("token 数值单位", () => {
  it("千位给 K、百万给 M、十亿给 B", () => {
    expect(tokenParts(999)).toEqual({ num: "999", unit: "" })
    expect(tokenParts(1_200)).toEqual({ num: "1.2", unit: "K" })
    expect(tokenParts(5_200)).toEqual({ num: "5.2", unit: "K" })
    expect(tokenParts(12_345_678)).toEqual({ num: "12.35", unit: "M" })
    expect(tokenParts(2_300_000_000)).toEqual({ num: "2.30", unit: "B" })
  })

  it("今日小数值不被抹平成 0.00M", () => {
    const today = tokenParts(1_200)

    expect(today.num).not.toBe("0.00")
    expect(today.unit).not.toBe("M")
  })

  it("零值与个位数原样显示", () => {
    expect(tokenParts(0)).toEqual({ num: "0", unit: "" })
    expect(tokenParts(9)).toEqual({ num: "9", unit: "" })
  })

  it("四舍五入到档位边界时升档，不出现 1000.0K / 1000.00M", () => {
    expect(tokenParts(999_949)).toEqual({ num: "999.9", unit: "K" })
    expect(tokenParts(999_950)).toEqual({ num: "1.00", unit: "M" })
    expect(tokenParts(999_994_999)).toEqual({ num: "999.99", unit: "M" })
    expect(tokenParts(999_995_000)).toEqual({ num: "1.00", unit: "B" })
  })
})

describe("formatToken 拼接", () => {
  it("带单位直接拼接，无单位时只给数字", () => {
    expect(formatToken(3_051_254)).toBe("3.05M")
    expect(formatToken(2_951_743)).toBe("2.95M")
    expect(formatToken(31_979)).toBe("32.0K")
    expect(formatToken(999)).toBe("999")
  })
})
