import { mount } from "@vue/test-utils"
import { describe, expect, it } from "vitest"
import ChatComposer from "@/modules/ai-assistant/components/ChatComposer.vue"
import {
  MAX_ATTACHMENTS,
  MAX_ATTACHMENT_BYTES,
  attachmentRejectReason,
  canSubmit,
  composerHint,
  formatBytes,
  shouldSendOnKey,
} from "@/modules/ai-assistant/helpers/composer"

describe("对话输入框键位", () => {
  it("单独回车只换行，不改发送", () => {
    expect(shouldSendOnKey({ key: "Enter", ctrlKey: false, metaKey: false })).toBe(false)
    expect(shouldSendOnKey({ key: "Enter", ctrlKey: true, metaKey: false })).toBe(true)
    expect(shouldSendOnKey({ key: "Enter", ctrlKey: false, metaKey: true })).toBe(true)
    expect(shouldSendOnKey({ key: "a", ctrlKey: true, metaKey: false })).toBe(false)
  })
})

describe("附件校验", () => {
  it("文档与图片可上传，exe 被拒", () => {
    expect(attachmentRejectReason({ name: "需求.md", size: 1024 }, 0)).toBe("")
    expect(attachmentRejectReason({ name: "截图.PNG", size: 1024 }, 0)).toBe("")
    expect(attachmentRejectReason({ name: "payload.exe", size: 1024 }, 0)).toContain("不支持的类型")
  })

  it("超过 20MB 或超过 5 个被拒", () => {
    expect(
      attachmentRejectReason({ name: "big.pdf", size: MAX_ATTACHMENT_BYTES + 1 }, 0),
    ).toContain("文件过大")
    expect(attachmentRejectReason({ name: "ok.md", size: 10 }, MAX_ATTACHMENTS)).toContain("最多")
  })
})

describe("发送闸门", () => {
  it("空内容不发，有文本或附件才发", () => {
    const base = { text: "", attachmentCount: 0, running: false, locked: false, uploading: false }
    expect(canSubmit(base)).toBe(false)
    expect(canSubmit({ ...base, text: "1. 开机" })).toBe(true)
    expect(canSubmit({ ...base, attachmentCount: 1 })).toBe(true)
    expect(canSubmit({ ...base, text: "1. 开机", running: true })).toBe(false)
    expect(canSubmit({ ...base, text: "1. 开机", locked: true })).toBe(false)
  })

  it("草稿助手提示与普通提示不同", () => {
    expect(composerHint(false, true)).toContain("草稿")
    expect(composerHint(false, false)).toContain("Ctrl+Enter")
  })
})

describe("体积展示", () => {
  it("按 B / KB / MB 分档", () => {
    expect(formatBytes(512)).toBe("512 B")
    expect(formatBytes(2048)).toBe("2.0 KB")
    expect(formatBytes(3 * 1024 * 1024)).toBe("3.0 MB")
    expect(formatBytes(0)).toBe("0 B")
  })
})

function mountComposer(props: Record<string, unknown> = {}) {
  return mount(ChatComposer, {
    props: {
      modelValue: "1. 开机",
      attachments: [],
      running: false,
      locked: false,
      uploading: false,
      ...props,
    },
  })
}

describe("输入框组件", () => {
  it("回车只换行，Ctrl+回车才发送", async () => {
    const wrapper = mountComposer()
    const input = wrapper.find("textarea")
    await input.trigger("keydown", { key: "Enter" })
    expect(wrapper.emitted("send")).toBeUndefined()

    await input.trigger("keydown", { key: "Enter", ctrlKey: true })
    expect(wrapper.emitted("send")).toHaveLength(1)
    wrapper.unmount()
  })

  it("草稿助手禁用发送并提示原因", () => {
    const wrapper = mountComposer({ locked: true })
    expect(wrapper.find("textarea").attributes("placeholder")).toContain("草稿")
    expect(wrapper.find('button[type="submit"]').attributes("disabled")).toBeDefined()
    wrapper.unmount()
  })

  it("附件以 chip 展示，可移除", async () => {
    const wrapper = mountComposer({
      attachments: [{ id: 7, name: "需求.md", kind: "document", size: 2048, thumb: "" }],
    })
    expect(wrapper.find(".chat-composer__chip-name").text()).toBe("需求.md")
    expect(wrapper.find(".chat-composer__chip-size").text()).toBe("2.0 KB")

    await wrapper.find(".chat-composer__chip-x").trigger("click")
    expect(wrapper.emitted("remove-attachment")?.[0]).toEqual([7])
    wrapper.unmount()
  })

  it("运行中发送与附件入口都不可用", () => {
    const wrapper = mountComposer({ running: true })
    expect(wrapper.find('button[type="submit"]').attributes("disabled")).toBeDefined()
    expect(wrapper.find(".chat-composer__attach").attributes("disabled")).toBeDefined()
    wrapper.unmount()
  })
})
