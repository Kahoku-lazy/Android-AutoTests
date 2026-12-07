import { describe, expect, it } from "vitest"
import { createOverlayGuard } from "@/shared/dev/overlay-guard"

function collector() {
  const messages: string[] = []
  return { messages, warn: (message: string) => messages.push(message) }
}

describe("[P0] overlay-guard", () => {
  it("同时打开两个阻塞层时告警并列出双方", () => {
    const { messages, warn } = collector()
    const guard = createOverlayGuard({ warn, now: () => 0, getModule: () => "/devices" })
    guard.open({ id: "a", template: "FormDialog" })
    guard.open({ id: "b", template: "ConfirmDialog" })
    expect(messages).toHaveLength(1)
    expect(messages[0]).toContain("[overlay-guard]")
    expect(messages[0]).toContain("同时打开了 2 个阻塞层")
    expect(messages[0]).toContain("FormDialog@/devices")
    expect(messages[0]).toContain("新开的是 ConfirmDialog")
  })

  it("关闭时缺原因要告警，带原因则静默", () => {
    const { messages, warn } = collector()
    const guard = createOverlayGuard({ warn, now: () => 0, getModule: () => "/cases" })
    guard.open({ id: "a", template: "FormDialog" })
    guard.close("a")
    expect(messages.some((message) => message.includes("没有带上关闭原因"))).toBe(true)

    guard.open({ id: "b", template: "NoticeDialog" })
    guard.close("b", "dismiss")
    expect(messages.filter((message) => message.includes("NoticeDialog"))).toHaveLength(0)
  })

  it("重复 open 同一 id 不重复登记，close 后快照为空", () => {
    const { warn } = collector()
    const guard = createOverlayGuard({ warn, now: () => 0, getModule: () => "/tasks" })
    guard.open({ id: "a", template: "FormDialog" })
    guard.open({ id: "a", template: "FormDialog" })
    expect(guard.snapshot()).toHaveLength(1)
    guard.close("a", "action")
    expect(guard.snapshot()).toHaveLength(0)
  })

  it("同一类告警只报一次，避免刷屏", () => {
    const { messages, warn } = collector()
    const guard = createOverlayGuard({ warn, now: () => 0, getModule: () => "/ops" })
    guard.open({ id: "a", template: "FormDialog" })
    guard.open({ id: "b", template: "NoticeDialog" })
    guard.open({ id: "c", template: "ConfirmDialog" })
    expect(messages.filter((message) => message.includes("同时打开了"))).toHaveLength(2)
  })
})
