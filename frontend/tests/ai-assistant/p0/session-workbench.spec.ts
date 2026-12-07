import { flushPromises, mount } from "@vue/test-utils"
import { describe, expect, it, vi } from "vitest"
import ElementPlus from "element-plus"
import SessionWorkbench from "@/modules/ai-assistant/components/SessionWorkbench.vue"
import type { AssistantCard } from "@/modules/ai-assistant/types"

const api = vi.hoisted(() => ({
  listSessions: vi.fn(),
  createSession: vi.fn(),
  closeThread: vi.fn(),
  deleteThread: vi.fn(),
  renameThread: vi.fn(),
  pollThread: vi.fn(),
  streamThread: vi.fn(async () => ({ status: "idle", seq: 0, rows: [] })),
  sendThread: vi.fn(),
  cancelThread: vi.fn(),
  listThreadLogs: vi.fn(),
  issueLogTicket: vi.fn(),
  threadLogUrl: vi.fn(),
  uploadThreadAttachment: vi.fn(),
  deleteThreadAttachment: vi.fn(),
  avatarUrl: vi.fn(),
}))

vi.mock("@/modules/ai-assistant/api/assistants", () => api)

const assistants: AssistantCard[] = [
  {
    assistant_id: "a1",
    display_name: "助手甲",
    has_avatar: false,
    marker: "teal",
    model_config_id: 1,
    provider: "deepseek",
    api_key_env: "DEEPSEEK_API_KEY",
    model_name: "deepseek-flash",
    base_url: "",
    api_protocol: "openai",
    system_prompt: "",
    agent_kind: "executor",
    tools: [],
  },
  {
    assistant_id: "a2",
    display_name: "助手乙",
    has_avatar: false,
    marker: "moss",
    model_config_id: 1,
    provider: "deepseek",
    api_key_env: "DEEPSEEK_API_KEY",
    model_name: "deepseek-flash",
    base_url: "",
    api_protocol: "openai",
    system_prompt: "",
    agent_kind: "verifier",
    tools: [],
  },
]

function session() {
  return {
    thread_id: "s1",
    status: "idle",
    title: "回归会话",
    assistant_id: "a1",
  }
}

function mountWorkbench(items = assistants) {
  return mount(SessionWorkbench, {
    props: { assistants: items },
    global: { plugins: [ElementPlus] },
  })
}

describe("会话台", () => {
  it("加载会话与消息", async () => {
    api.listSessions.mockResolvedValue([session()])
    api.pollThread.mockResolvedValue({
      status: "idle",
      messages: [
        {
          role: "assistant",
          assistant_id: "a1",
          content: "第一轮回复",
          created_at: "2026-12-03T18:00:00+08:00",
        },
      ],
    })
    api.listThreadLogs.mockResolvedValue([])

    const wrapper = mountWorkbench()
    await flushPromises()

    expect(wrapper.text()).toContain("对话窗口")
    expect(wrapper.text()).toContain("回归会话")
    expect(wrapper.text()).toContain("第一轮回复")
    expect(wrapper.text()).toContain("助手甲")
    wrapper.unmount()
  })

  it("切换助手后发送带 assistant_id", async () => {
    api.listSessions.mockResolvedValue([session()])
    api.pollThread.mockResolvedValue({ status: "idle", messages: [] })
    api.listThreadLogs.mockResolvedValue([])
    api.sendThread.mockResolvedValue(undefined)

    const wrapper = mountWorkbench()
    await flushPromises()

    await wrapper.find(".assistant-switch").trigger("click")
    const rows = wrapper.findAll(".assistant-row")
    await rows[1].trigger("click")

    await wrapper.find("textarea").setValue("换乙来回答")
    await wrapper.find(".chat-composer__send").trigger("click")
    await flushPromises()

    expect(api.sendThread).toHaveBeenCalledWith("s1", "换乙来回答", [], "a2")
    wrapper.unmount()
  })

  it("运行中禁用助手切换", async () => {
    api.listSessions.mockResolvedValue([session()])
    api.pollThread.mockResolvedValue({ status: "running", messages: [] })
    api.listThreadLogs.mockResolvedValue([])

    const wrapper = mountWorkbench()
    await flushPromises()

    expect(wrapper.find(".assistant-switch").attributes("disabled")).toBeDefined()
    expect(wrapper.text()).toContain("这一轮还在跑")
    wrapper.unmount()
  })
})


describe("会话台交互收口", () => {
  it("删除图标在右上角，不再用文字关闭", async () => {
    api.listSessions.mockResolvedValue([session()])
    api.pollThread.mockResolvedValue({ status: "idle", messages: [] })
    api.listThreadLogs.mockResolvedValue([])

    const wrapper = mountWorkbench()
    await flushPromises()

    const deleteButton = wrapper.find(".session-item-wrap .session-delete--card")
    expect(deleteButton.exists()).toBe(true)
    expect(wrapper.find(".session-head .session-delete").exists()).toBe(false)
    expect(wrapper.text()).not.toContain("关闭对话")
    expect(deleteButton.attributes("aria-label")).toBe("删除对话")
    wrapper.unmount()
  })

  it("双击标题可重命名", async () => {
    api.listSessions.mockResolvedValue([session()])
    api.pollThread.mockResolvedValue({ status: "idle", messages: [] })
    api.listThreadLogs.mockResolvedValue([])
    api.renameThread.mockResolvedValue({ thread_id: "s1", title: "登录回归" })

    const wrapper = mountWorkbench()
    await flushPromises()

    await wrapper.find(".session-item__conversation").trigger("dblclick")
    const input = wrapper.find(".session-item__rename")
    expect(input.exists()).toBe(true)
    await input.setValue("登录回归")
    await input.trigger("keyup.enter")
    await flushPromises()

    expect(api.renameThread).toHaveBeenCalledWith("s1", "登录回归")
    expect(wrapper.find(".session-item__conversation").text()).toContain("登录回归")
    wrapper.unmount()
  })

  it("模型切换在输入区右侧，且不再显示消息模型", async () => {
    api.listSessions.mockResolvedValue([session()])
    api.pollThread.mockResolvedValue({
      status: "idle",
      messages: [
        {
          role: "assistant",
          assistant_id: "a1",
          content: "回复",
          created_at: "2026-12-03T18:00:00+08:00",
        },
      ],
    })
    api.listThreadLogs.mockResolvedValue([])

    const wrapper = mountWorkbench()
    await flushPromises()

    const switchButton = wrapper.find(".session-composer .assistant-switch")
    expect(switchButton.exists()).toBe(true)
    expect(wrapper.find(".session-head .assistant-switch").exists()).toBe(false)
    const html = wrapper.html()
    expect(html.indexOf("assistant-switch")).toBeLessThan(html.indexOf("chat-composer__send"))
    expect(wrapper.find(".msg-model").exists()).toBe(false)
    wrapper.unmount()
  })

  it("会话栏可收起再展开", async () => {
    api.listSessions.mockResolvedValue([session()])
    api.pollThread.mockResolvedValue({ status: "idle", messages: [] })
    api.listThreadLogs.mockResolvedValue([])

    const wrapper = mountWorkbench()
    await flushPromises()

    await wrapper.find(".rail-icon").trigger("click")
    expect(wrapper.find(".session-rail").exists()).toBe(false)
    await wrapper.find(".rail-icon--expand").trigger("click")
    expect(wrapper.find(".session-rail").exists()).toBe(true)
    wrapper.unmount()
  })
})


describe("消息分页", () => {
  it("先加载最新 50 条，再按游标补更早消息", async () => {
    const rows = (start: number, end: number) =>
      Array.from({ length: end - start + 1 }, (_, offset) => ({
        id: start + offset,
        role: "user" as const,
        assistant_id: "a1",
        content: `message ${start + offset}`,
        created_at: "2026-12-03T18:00:00+08:00",
      }))

    api.listSessions.mockResolvedValue([session()])
    api.listThreadLogs.mockResolvedValue([])
    api.pollThread.mockImplementation(
      async (_id: string, options: { before?: number; limit?: number } = {}) => {
        if (options.before) {
          return { status: "idle", messages: rows(1, 50), has_more: false, next_before: 0 }
        }
        return { status: "idle", messages: rows(51, 100), has_more: true, next_before: 51 }
      },
    )

    const wrapper = mountWorkbench()
    await flushPromises()

    expect(wrapper.findAll(".msg")).toHaveLength(50)
    const older = wrapper.find(".session-older")
    expect(older.exists()).toBe(true)
    await older.trigger("click")
    await flushPromises()

    expect(api.pollThread).toHaveBeenCalledWith("s1", { before: 51, limit: 50 })
    expect(wrapper.findAll(".msg")).toHaveLength(100)
    expect(wrapper.find(".session-older").exists()).toBe(false)
    wrapper.unmount()
  })
})


describe("会话草稿", () => {
  it("切换会话保留各自草稿", async () => {
    api.listSessions.mockResolvedValue([
      session(),
      { thread_id: "s2", status: "idle", title: "第二个会话", assistant_id: "a2" },
    ])
    api.pollThread.mockResolvedValue({ status: "idle", messages: [] })
    api.listThreadLogs.mockResolvedValue([])

    const wrapper = mountWorkbench()
    await flushPromises()

    const input = () => wrapper.find("textarea").element as HTMLTextAreaElement
    await wrapper.find("textarea").setValue("第一个会话的草稿")
    await wrapper.findAll(".session-item")[1].trigger("click")
    await flushPromises()
    expect(input().value).toBe("")

    await wrapper.find("textarea").setValue("第二个会话的草稿")
    await wrapper.findAll(".session-item")[0].trigger("click")
    await flushPromises()
    expect(input().value).toBe("第一个会话的草稿")

    await wrapper.findAll(".session-item")[1].trigger("click")
    await flushPromises()
    expect(input().value).toBe("第二个会话的草稿")
    wrapper.unmount()
  })
})


describe("消息附件", () => {
  it("图片显示懒加载缩略图，文档显示文件名", async () => {
    api.listSessions.mockResolvedValue([session()])
    api.pollThread.mockResolvedValue({
      status: "idle",
      messages: [
        {
          role: "user",
          assistant_id: "a1",
          content: "看图",
          created_at: "2026-12-03T18:00:00+08:00",
          attachments: [
            { id: 1, name: "截图.png", kind: "image", size: 1024, thumb: "abc" },
            { id: 2, name: "需求.md", kind: "document", size: 2048, thumb: "" },
          ],
        },
      ],
    })
    api.listThreadLogs.mockResolvedValue([])

    const wrapper = mountWorkbench()
    await flushPromises()

    expect(wrapper.find(".msg-thumb").exists()).toBe(true)
    expect(wrapper.text()).toContain("需求.md")
    wrapper.unmount()
  })
})


describe("流式输出", () => {
  it("运行中逐段追加草稿消息", async () => {
    api.listSessions.mockResolvedValue([session()])
    api.pollThread.mockResolvedValue({ status: "running", messages: [] })
    api.streamThread.mockResolvedValue({
      status: "running",
      seq: 2,
      rows: [
        { seq: 1, t: "delta", text: "正在" },
        { seq: 2, t: "delta", text: "输出" },
      ],
    })
    api.listThreadLogs.mockResolvedValue([])

    const wrapper = mountWorkbench()
    await flushPromises()

    expect(wrapper.find(".msg--live").exists()).toBe(true)
    expect(wrapper.text()).toContain("正在输出")
    wrapper.unmount()
  })
})


describe("对话卡片信息", () => {
  it("显示模型与四种运行状态", async () => {
    api.listSessions.mockResolvedValue([
      { thread_id: "s1", status: "idle", title: "未开始", assistant_id: "a1" },
      { thread_id: "s2", status: "done", title: "已完成", assistant_id: "a1" },
      { thread_id: "s3", status: "interrupted", title: "已中断", assistant_id: "a1" },
      { thread_id: "s4", status: "running", title: "进行中", assistant_id: "a1" },
      { thread_id: "s5", status: "cancelled", title: "已取消", assistant_id: "a1" },
    ])
    api.pollThread.mockResolvedValue({ status: "idle", messages: [] })
    api.listThreadLogs.mockResolvedValue([])

    const wrapper = mountWorkbench()
    await flushPromises()

    expect(wrapper.text()).toContain("助手甲")
    expect(wrapper.find(".session-item__title-row .session-status").exists()).toBe(true)
    const labels = wrapper.findAll(".session-status").map((node) => node.attributes("aria-label"))
    expect(labels).toEqual(
      expect.arrayContaining(["进行中", "已完成", "已中断", "未开始", "已取消"]),
    )
    const tones = wrapper
      .findAll(".session-item-wrap")
      .map((node) => node.attributes("style"))
    expect(new Set(tones).size).toBe(tones.length)
    wrapper.unmount()
  })
})


describe("助手头像", () => {
  it("有头像时显示图片，没有头像时回退纯色", async () => {
    api.listSessions.mockResolvedValue([session()])
    api.pollThread.mockResolvedValue({ status: "idle", messages: [] })
    api.listThreadLogs.mockResolvedValue([])
    api.avatarUrl.mockResolvedValue("data:image/jpeg;base64,avatar")

    const wrapper = mountWorkbench([{ ...assistants[0], has_avatar: true }, assistants[1]])
    await flushPromises()

    const image = wrapper.find(".assistant-switch img")
    expect(image.exists()).toBe(true)
    expect(image.attributes("src")).toContain("avatar")
    wrapper.unmount()
  })
})
