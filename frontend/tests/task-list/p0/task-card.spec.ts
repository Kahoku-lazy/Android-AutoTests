import { describe, expect, it } from "vitest"
import {
  formatTaskCost,
  formatTaskCreator,
  formatTaskDuration,
  taskCreatedDate,
  taskCreatedTime,
} from "@/modules/task-list/helpers/task-card"

describe("formatTaskCost / formatTaskDuration", () => {
  it("费用四位小数带元，缺省为 0.0000 元", () => {
    expect(formatTaskCost()).toBe("0.0000 元")
    expect(formatTaskCost(0.01234)).toBe("0.0123 元")
    expect(formatTaskCost(0.02745456)).toBe("0.0275 元")
    expect(formatTaskCost(0.78620544)).toBe("0.7862 元")
    expect(formatTaskCost(-1)).toBe("0.0000 元")
  })

  it("缺开始或结束时耗时为 —", () => {
    expect(formatTaskDuration()).toBe("—")
    expect(formatTaskDuration("2026-09-16 14:00:00")).toBe("—")
    expect(formatTaskDuration("2026-09-16 14:00:00", "2026-09-16 14:01:05")).toBe("≈ 1m 5s")
  })
})

describe("formatTaskCreator", () => {
  it("显示提交人账号名并去掉首尾空白", () => {
    expect(formatTaskCreator("admin")).toBe("admin")
    expect(formatTaskCreator("  Kahoku  ")).toBe("Kahoku")
  })

  it("没有账号名时降级为 —", () => {
    expect(formatTaskCreator()).toBe("—")
    expect(formatTaskCreator("")).toBe("—")
    expect(formatTaskCreator("   ")).toBe("—")
  })
})

describe("taskCreatedDate / taskCreatedTime", () => {
  it("日期与时刻拆成两行，时刻截到秒", () => {
    expect(taskCreatedDate("2026-12-10 15:55:42.666033")).toBe("2026-12-10")
    expect(taskCreatedTime("2026-12-10 15:55:42.666033")).toBe("15:55:42")
  })

  it("没有创建时间时日期为 —、时刻为空", () => {
    expect(taskCreatedDate()).toBe("—")
    expect(taskCreatedTime()).toBe("")
    expect(taskCreatedDate("   ")).toBe("—")
  })

  it("只有日期时不编造时刻", () => {
    expect(taskCreatedDate("2026-12-10")).toBe("2026-12-10")
    expect(taskCreatedTime("2026-12-10")).toBe("")
  })
})
