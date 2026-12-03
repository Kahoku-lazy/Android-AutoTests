import { describe, expect, it } from "vitest"
import { mount } from "@vue/test-utils"
import { ORDINAL_GLYPHS, ordinalDigits, ordinalNumber } from "@/shared/helpers/ordinalMark"
import OrdinalMark from "@/shared/components/OrdinalMark.vue"

describe("区块序号字形", () => {
  it("单个数字补零成两位", () => {
    expect(ordinalNumber(1)).toBe("01")
    expect(ordinalNumber(9)).toBe("09")
  })

  it("两位数原样输出", () => {
    expect(ordinalNumber(12)).toBe("12")
    expect(ordinalNumber(99)).toBe("99")
  })

  it("越界值夹到合法区间", () => {
    expect(ordinalNumber(0)).toBe("01")
    expect(ordinalNumber(-3)).toBe("01")
    expect(ordinalNumber(100)).toBe("99")
    expect(ordinalNumber(Number.NaN)).toBe("01")
  })

  it("两个数字各取一条手绘路径，左位红右位蓝", () => {
    const digits = ordinalDigits(3)

    expect(digits).toHaveLength(2)
    expect(digits[0].isRed).toBe(true)
    expect(digits[1].isRed).toBe(false)
    expect(digits[0].glyph).toBe(ORDINAL_GLYPHS["0"])
    expect(digits[1].glyph).toBe(ORDINAL_GLYPHS["3"])
  })

  it("左右两位带不同倾角且横向错开", () => {
    const [left, right] = ordinalDigits(1)

    expect(left.transform).toContain("rotate(-2.6")
    expect(right.transform).toContain("rotate(1.8")
    expect(left.transform).not.toBe(right.transform)
  })

  it("十个数字都有字形", () => {
    expect(Object.keys(ORDINAL_GLYPHS).sort()).toEqual(
      ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"].sort(),
    )
  })

  it("aria 文案取归一后的数字，越界输入也与渲染一致", () => {
    expect(mount(OrdinalMark, { props: { value: 3 } }).attributes("aria-label")).toBe("第 3 个区块")
    expect(mount(OrdinalMark, { props: { value: 0 } }).attributes("aria-label")).toBe("第 1 个区块")
    expect(
      mount(OrdinalMark, { props: { value: 3, label: "章节" } }).attributes("aria-label"),
    ).toBe("第 3 个章节")
  })
})
