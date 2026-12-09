import { flushPromises, mount } from "@vue/test-utils"
import { describe, expect, it, vi } from "vitest"
import AssistantEditor from "@/modules/ai-assistant/components/AssistantEditor.vue"

const createAssistant = vi.fn(async (_payload?: unknown) => ({ assistant_id: "20261116_K3M" }))
const deleteAssistant = vi.fn(async (_id?: string) => undefined)

vi.mock("@/modules/ai-assistant/api/assistants", () => ({
  listModelOptions: vi.fn(async () => [
    { id: 1, provider: "deepseek", model_name: "deepseek-flash", model_kind: "chat" },
  ]),
  listToolCatalog: vi.fn(async () => []),
  listSkillCatalog: vi.fn(async () => []),
  createAssistant: (payload: unknown) => createAssistant(payload),
  deleteAssistant: (id: string) => deleteAssistant(id),
  updateAssistant: vi.fn(),
  avatarUrl: vi.fn(async () => ""),
}))

vi.mock("element-plus", () => ({
  ElMessage: { error: vi.fn(), success: vi.fn(), warning: vi.fn() },
}))

vi.mock("@/shared/components/patterns/confirm", () => ({
  confirmDecision: vi.fn(async () => true),
}))

import { confirmDecision } from "@/shared/components/patterns/confirm"

function handle(wrapper: ReturnType<typeof mount>): AssistantEditorHandle {
  return wrapper.vm as unknown as AssistantEditorHandle
}

interface AssistantEditorHandle {
  save: () => Promise<void>
  remove: () => Promise<void>
  saving: boolean
  deleting: boolean
}

describe("助手配置弹窗", () => {
  it("头像在名称上方", async () => {
    const wrapper = mount(AssistantEditor)
    await flushPromises()
    const labels = wrapper.findAll(".assistant-field__label").map((node) => node.text())
    expect(labels[0]).toBe("头像")
    expect(labels[1]).toBe("名称")
  })

  async function fillAgentFields(wrapper: ReturnType<typeof mount>): Promise<void> {
    await wrapper.find("input.assistant-input").setValue("小助")
    await wrapper.findAll("select")[0].setValue("1")
    await wrapper.find('input[type="radio"][value="executor"]').setValue()
  }

  it("不选工具也能提交", async () => {
    const wrapper = mount(AssistantEditor)
    await flushPromises()
    await fillAgentFields(wrapper)
    await handle(wrapper).save()
    await flushPromises()
    expect(createAssistant).toHaveBeenCalledWith(
      expect.objectContaining({
        tools: [],
        display_name: "小助",
        model_config_id: 1,
        agent_kind: "executor",
      }),
    )
  })

  it("接口拒绝未知函数时展示错误", async () => {
    createAssistant.mockRejectedValueOnce({ message: "未知工具：not_a_tool" })
    const wrapper = mount(AssistantEditor)
    await flushPromises()
    await fillAgentFields(wrapper)
    await handle(wrapper).save()
    await flushPromises()
    expect(wrapper.text()).toContain("未知工具")
  })

  it("新建时没有删除按钮", async () => {
    const wrapper = mount(AssistantEditor)
    await flushPromises()
    expect(wrapper.findAll("button").some((node) => node.text() === "删除")).toBe(false)
  })

  it("编辑时确认后删除该助手", async () => {
    const wrapper = mount(AssistantEditor, {
      props: {
        card: {
          assistant_id: "20261116_K3M",
          display_name: "小助",
          has_avatar: false,
          marker: "teal",
          model_config_id: 1,
          provider: "deepseek",
          api_key_env: "DEEPSEEK_API_KEY",
          model_name: "deepseek-flash",
          base_url: "https://api.deepseek.com",
          api_protocol: "deepseek",
          system_prompt: "",
          agent_kind: "executor",
          tools: [],
        },
      },
    })
    await flushPromises()
    await handle(wrapper).remove()
    await flushPromises()
    expect(deleteAssistant).toHaveBeenCalledWith("20261116_K3M")
    expect(wrapper.emitted("deleted")).toHaveLength(1)
  })

  it("被工作流占用时拒绝删除并点名", async () => {
    deleteAssistant.mockClear()
    const wrapper = mount(AssistantEditor, {
      props: {
        card: {
          assistant_id: "20261116_K3M",
          display_name: "小助",
          has_avatar: false,
          marker: "teal",
          model_config_id: 1,
          provider: "deepseek",
          api_key_env: "DEEPSEEK_API_KEY",
          model_name: "deepseek-flash",
          base_url: "https://api.deepseek.com",
          api_protocol: "deepseek",
          system_prompt: "",
          agent_kind: "executor",
          tools: [],
        },
        workflows: [
          {
            id: 1,
            name: "登录回归",
            executor_assistant_id: "20261116_K3M",
            verifier_assistant_id: "20261116_OTH",
          },
        ],
      },
    })
    await flushPromises()
    await handle(wrapper).remove()
    await flushPromises()
    expect(deleteAssistant).not.toHaveBeenCalled()
    expect(wrapper.text()).toContain("登录回归")
    expect(wrapper.emitted("deleted")).toBeUndefined()
  })

  it("取消确认时不删除", async () => {
    deleteAssistant.mockClear()
    vi.mocked(confirmDecision).mockResolvedValueOnce(false)
    const wrapper = mount(AssistantEditor, {
      props: {
        card: {
          assistant_id: "20261116_K3M",
          display_name: "小助",
          has_avatar: false,
          marker: "teal",
          model_config_id: 1,
          provider: "deepseek",
          api_key_env: "DEEPSEEK_API_KEY",
          model_name: "deepseek-flash",
          base_url: "https://api.deepseek.com",
          api_protocol: "deepseek",
          system_prompt: "",
          agent_kind: "executor",
          tools: [],
        },
      },
    })
    await flushPromises()
    await handle(wrapper).remove()
    await flushPromises()
    expect(deleteAssistant).not.toHaveBeenCalled()
  })
})
