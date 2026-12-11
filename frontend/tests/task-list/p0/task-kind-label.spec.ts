import { describe, expect, it } from "vitest"
import {
  orchestrationLabel,
  taskKindLabel,
  taskResultGlyph,
  taskResultVisual,
} from "@/modules/task-list/constants"
import { NAV_CATEGORIES } from "@/shared/components/sidebarNavConfig"

describe("任务卡类型与侧栏入口", () => {
  it("三类任务各有自己的文案", () => {
    expect(taskKindLabel("assistant_sop")).toBe("SOP")
    expect(taskKindLabel("case_authoring")).toBe("用例编写")
    expect(taskKindLabel("device_control")).toBe("设备执行")
  })

  it("「结果」分组里保留任务清单入口", () => {
    const group = NAV_CATEGORIES.find((item) => item.key === "ai-tasks")
    expect(group?.label).toBe("结果")
    expect(group?.items.map((item) => item.path)).toContain("/tasks")
  })
})

describe("结果列符号", () => {
  it("成功与失败用 ✅ / ❌", () => {
    expect(taskResultVisual("completed")).toBe("success")
    expect(taskResultVisual("success")).toBe("success")
    expect(taskResultGlyph("completed")).toBe("✅")
    expect(taskResultVisual("failed")).toBe("failed")
    expect(taskResultGlyph("failed")).toBe("❌")
  })

  it("执行中与暂停用动效，取消与中断仍是文字", () => {
    expect(taskResultVisual("running")).toBe("spin")
    expect(taskResultVisual("paused")).toBe("spin")
    expect(taskResultGlyph("running")).toBe("")
    expect(taskResultVisual("cancelled")).toBe("text")
    expect(taskResultGlyph("cancelled")).toBe("")
    expect(taskResultVisual("interrupted")).toBe("text")
    expect(taskResultVisual("pending")).toBe("text")
  })

  it("编排标签用中文口径", () => {
    expect(orchestrationLabel("sop")).toBe("SOP")
    expect(orchestrationLabel("goal")).toBe("目标")
    expect(orchestrationLabel("team")).toBe("团队")
    expect(orchestrationLabel("")).toBe("—")
  })
})
