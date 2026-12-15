import { nextTick } from "vue"
import { defineComponent } from "vue"
import { flushPromises, mount } from "@vue/test-utils"
import { beforeEach, describe, expect, it, vi } from "vitest"
import AssistantForm from "@/modules/ai-assistant/components/AssistantForm.vue"
import type { AssistantCard, SopWorkflow } from "@/modules/ai-assistant/types"

const api = vi.hoisted(() => ({
  listModelOptions: vi.fn(async () => [
    { id: 1, provider: "deepseek", model_name: "deepseek-flash", model_kind: "chat" },
  ]),
  listToolCatalog: vi.fn(async () => [
    {
      domain: "adb",
      label: "adb",
      presets: [
        { id: "all", label: "全部" },
        { id: "readonly", label: "只读" },
      ],
      tools: [],
    },
  ]),
  listSkillCatalog: vi.fn(async () => [
    {
      name: "device-management",
      description: "查看与搜索平台已接入的安卓设备",
      category: "platform",
      tools: [{ domain: "adb", preset: "all" }],
    },
  ]),
  createAssistant: vi.fn(async (_payload?: unknown) => ({ assistant_id: "20261116_K3M" })),
  updateAssistant: vi.fn(async (_id?: string, _payload?: unknown) => ({
    assistant_id: "20261116_K3M",
  })),
  deleteAssistant: vi.fn(async (_id?: string) => undefined),
  avatarUrl: vi.fn(async () => ""),
}))

vi.mock("@/modules/ai-assistant/api/assistants", () => api)

vi.mock("element-plus", () => ({
  ElMessage: { error: vi.fn(), success: vi.fn(), warning: vi.fn() },
}))

vi.mock("@/shared/components/patterns/confirm", () => ({
  confirmDecision: vi.fn(async () => true),
}))

import { confirmDecision } from "@/shared/components/patterns/confirm"

const ControlSelectStub = defineComponent({
  name: "ControlSelect",
  props: {
    modelValue: { type: [String, Number], default: null },
    options: { type: Array, default: () => [] },
    placeholder: { type: String, default: "" },
    width: { type: String, default: "md" },
  },
  emits: ["update:modelValue"],
  setup(props, { emit }) {
    function onChange(event: Event): void {
      const raw = (event.target as HTMLSelectElement).value
      const options = props.options as { value: string | number; label: string }[]
      const found = options.find((item) => String(item.value) === raw)
      emit("update:modelValue", found ? found.value : raw)
    }
    return { onChange }
  },
  template: `<select class="control-select-stub" :value="modelValue == null ? '' : String(modelValue)" @change="onChange">
    <option v-for="item in options" :key="String(item.value)" :value="String(item.value)">{{ item.label }}</option>
  </select>`,
})

function handle(wrapper: ReturnType<typeof mount>): AssistantFormHandle {
  return wrapper.vm as unknown as AssistantFormHandle
}

interface AssistantFormHandle {
  save: () => Promise<void>
  remove: () => Promise<void>
  saving: boolean
  deleting: boolean
  dirty: boolean
}

function mountForm(props: { card?: AssistantCard | null; workflows?: SopWorkflow[] } = {}) {
  return mount(AssistantForm, {
    props,
    global: { stubs: { ControlSelect: ControlSelectStub } },
  })
}

const card: AssistantCard = {
  assistant_id: "20261116_K3M",
  display_name: "小助",
  has_avatar: false,
  marker: "teal",
  model_config_id: 1,
  provider: "deepseek",
  api_key_env: "DEEPSEEK_API_KEY",
  model_name: "deepseek-flash",
  base_url: "https://api.deepseek.com",
  system_prompt: "你是执行者",
  agent_kind: "executor",
  tools: [],
  skills: ["device-management"],
}

async function fillAgentFields(wrapper: ReturnType<typeof mount>): Promise<void> {
  await wrapper.find("input.assistant-input").setValue("小助")
  const selects = wrapper.findAll("select.control-select-stub")
  await selects[0].setValue("1")
  const executor = wrapper.findAll(".control-seg__item").find((node) => node.text() === "执行者")
  await executor?.trigger("click")
}

function pickSeg(wrapper: ReturnType<typeof mount>, label: string) {
  return wrapper.findAll(".control-seg__item").find((node) => node.text() === label)
}

describe("助手配置表单", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(confirmDecision).mockResolvedValue(true)
    api.createAssistant.mockResolvedValue({ assistant_id: "20261116_K3M" })
    api.updateAssistant.mockResolvedValue({ assistant_id: "20261116_K3M" })
  })

  it("三个分区依次呈现且头像在身份段第一个出现", async () => {
    const wrapper = mountForm()
    await flushPromises()
    const titles = wrapper
      .findAll(".assistant-form__section .doc-section__title")
      .map((node) => node.text())
    expect(titles).toEqual(["身份", "系统提示词", "工具与技能"])

    const identity = wrapper.find("#assistant-sec-identity")
    expect(identity.find(".assistant-avatar").exists()).toBe(true)
    expect(identity.html().indexOf("assistant-avatar")).toBeLessThan(
      identity.html().indexOf("assistant-form__grid"),
    )
    expect(identity.findAll(".assistant-field__label").map((node) => node.text())).toEqual([
      "名称",
      "Agent 类型",
      "模型配置",
    ])
  })

  it("Agent 类型以单选分段呈现", async () => {
    const wrapper = mountForm()
    await flushPromises()
    const labels = wrapper.findAll(".control-seg__item").map((node) => node.text())
    expect(labels).toEqual(["执行者", "验收者", "规划者"])
    await pickSeg(wrapper, "验收者")?.trigger("click")
    expect(pickSeg(wrapper, "验收者")?.classes()).toContain("is-active")
    expect(pickSeg(wrapper, "执行者")?.classes()).not.toContain("is-active")
  })

  it("技能空组收敛成一行且卡片展示附带工具数", async () => {
    const wrapper = mountForm()
    await flushPromises()
    const skills = wrapper.findAll(".assistant-skill")
    expect(skills).toHaveLength(1)
    expect(skills[0].find(".assistant-skill__name").text()).toBe("device-management")
    expect(skills[0].find(".assistant-skill__tools").text()).toBe("附带 1 个工具")
    expect(wrapper.text()).toContain("管理员专属、通用技能暂无可用")
    expect(wrapper.text()).not.toContain("暂无技能")
  })

  it("未选基础工具域时不出现预设，选中后出现并可切只读", async () => {
    const wrapper = mountForm()
    await flushPromises()
    expect(wrapper.text()).not.toContain("只读")
    const selects = wrapper.findAll("select.control-select-stub")
    await selects[1].setValue("adb")
    await nextTick()
    expect(wrapper.text()).toContain("全部")
    const readonly = pickSeg(wrapper, "只读")
    expect(readonly).toBeTruthy()
    await readonly?.trigger("click")
    expect(readonly?.classes()).toContain("is-active")
  })

  it("不选工具也能提交", async () => {
    const wrapper = mountForm()
    await flushPromises()
    await fillAgentFields(wrapper)
    await handle(wrapper).save()
    await flushPromises()
    expect(api.createAssistant).toHaveBeenCalledWith(
      expect.objectContaining({
        tools: [],
        display_name: "小助",
        model_config_id: 1,
        agent_kind: "executor",
      }),
    )
  })

  it("工具域与只读预设随保存提交", async () => {
    const wrapper = mountForm()
    await flushPromises()
    await fillAgentFields(wrapper)
    const selects = wrapper.findAll("select.control-select-stub")
    await selects[1].setValue("adb")
    await nextTick()
    await pickSeg(wrapper, "只读")?.trigger("click")
    await handle(wrapper).save()
    await flushPromises()
    expect(api.createAssistant).toHaveBeenCalledWith(
      expect.objectContaining({
        tools: [{ domain: "adb", preset: "readonly", add: [], remove: [] }],
      }),
    )
  })

  it("编辑时预填名称、提示词、类型、模型与技能", async () => {
    const wrapper = mountForm({ card })
    await flushPromises()
    expect((wrapper.find("input.assistant-input").element as HTMLInputElement).value).toBe("小助")
    expect((wrapper.find("textarea.assistant-textarea").element as HTMLTextAreaElement).value).toBe(
      "你是执行者",
    )
    expect(pickSeg(wrapper, "执行者")?.classes()).toContain("is-active")
    const selects = wrapper.findAll("select.control-select-stub")
    expect((selects[0].element as HTMLSelectElement).value).toBe("1")
    expect((wrapper.find('.assistant-skill input[type="checkbox"]').element as HTMLInputElement).checked).toBe(
      true,
    )
  })

  it("提示词显示行数与字数并可页内放大", async () => {
    const wrapper = mountForm({ card })
    await flushPromises()
    expect(wrapper.find(".assistant-prompt__foot").text()).toContain("1 行")
    expect(wrapper.find(".assistant-prompt__foot").text()).toContain("5 字")
    const big = wrapper
      .findAll(".assistant-form__tools button")
      .find((node) => node.text() === "放大编辑")
    await big?.trigger("click")
    expect(wrapper.find(".assistant-textarea--big").exists()).toBe(true)
  })

  it("保存后表单回到未修改状态", async () => {
    const wrapper = mountForm()
    await flushPromises()
    await fillAgentFields(wrapper)
    expect(handle(wrapper).dirty).toBe(true)
    await handle(wrapper).save()
    await flushPromises()
    expect(handle(wrapper).dirty).toBe(false)
  })

  it("接口拒绝未知函数时展示错误", async () => {
    api.createAssistant.mockRejectedValueOnce({ message: "未知工具：not_a_tool" })
    const wrapper = mountForm()
    await flushPromises()
    await fillAgentFields(wrapper)
    await handle(wrapper).save()
    await flushPromises()
    expect(wrapper.text()).toContain("未知工具")
  })

  it("新建时没有删除按钮", async () => {
    const wrapper = mountForm()
    await flushPromises()
    expect(wrapper.findAll("button").some((node) => node.text() === "删除")).toBe(false)
  })

  it("编辑时确认后删除该助手", async () => {
    const wrapper = mountForm({ card })
    await flushPromises()
    await handle(wrapper).remove()
    await flushPromises()
    expect(api.deleteAssistant).toHaveBeenCalledWith("20261116_K3M")
    expect(wrapper.emitted("deleted")).toHaveLength(1)
  })

  it("被工作流占用时拒绝删除并点名", async () => {
    const workflows: SopWorkflow[] = [
      {
        id: 1,
        name: "登录回归",
        executor_assistant_id: "20261116_K3M",
        verifier_assistant_id: "20261116_OTH",
      },
    ]
    const wrapper = mountForm({ card, workflows })
    await flushPromises()
    await handle(wrapper).remove()
    await flushPromises()
    expect(api.deleteAssistant).not.toHaveBeenCalled()
    expect(wrapper.text()).toContain("登录回归")
    expect(wrapper.emitted("deleted")).toBeUndefined()
  })

  it("取消确认时不删除", async () => {
    vi.mocked(confirmDecision).mockResolvedValueOnce(false)
    const wrapper = mountForm({ card })
    await flushPromises()
    await handle(wrapper).remove()
    await flushPromises()
    expect(api.deleteAssistant).not.toHaveBeenCalled()
  })
})
