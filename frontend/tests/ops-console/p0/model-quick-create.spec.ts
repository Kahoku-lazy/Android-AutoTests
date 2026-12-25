import { beforeEach, describe, expect, it, vi } from "vitest"
import { flushPromises, mount, type DOMWrapper } from "@vue/test-utils"
import { nextTick } from "vue"

const api = vi.hoisted(() => ({
  listModelConfigs: vi.fn(),
  discoverQuickModels: vi.fn(),
  createQuickModelConfig: vi.fn(),
  updateQuickModelConfig: vi.fn(),
  deleteModelConfig: vi.fn(),
}))

vi.mock("@/modules/ops-console/api", () => api)

import ModelConfigs from "@/modules/ops-console/model-configs.vue"
import ModelQuickCreateDialog from "@/modules/ops-console/components/ModelQuickCreateDialog.vue"
import type { OpsModelConfig } from "@/modules/ops-console/types"

const EDIT_CONFIG: OpsModelConfig = {
  id: 7,
  provider: "my-gateway",
  source: "quick-edit",
  credential_type: "openai_credential",
  connection: { base_url: "https://edit.example.test/v1" },
  model_class: "openai_chat",
  model_kind: "chat",
  input_types: ["text/plain"],
  context_size: 128000,
  enabled: true,
  voice: "",
  dimensions: null,
  api_key_env: "OPENAI_API_KEY#edit",
  base_url: "https://edit.example.test/v1",
  model_name: "gpt-4.1-mini",
}

const EMBEDDING_EDIT_CONFIG: OpsModelConfig = {
  id: 9,
  provider: "向量网关",
  source: "quick-embedding",
  credential_type: "dashscope_credential",
  connection: { base_url: "https://embedding.example.test/v1" },
  model_class: "dashscope_embedding",
  model_kind: "embedding",
  input_types: ["text/plain"],
  context_size: 8192,
  enabled: true,
  voice: "",
  dimensions: 1024,
  api_key_env: "DASHSCOPE_API_KEY#embedding",
  base_url: "https://embedding.example.test/v1",
  model_name: "text-embedding-v4",
}

const LEGACY_TTS_CONFIG = {
  ...EDIT_CONFIG,
  id: 8,
  provider: "dashscope",
  source: "DASHSCOPE",
  credential_type: "dashscope_credential",
  model_class: "",
  model_kind: "tts",
  input_types: null,
  voice: "Cherry",
  model_name: "qwen3-tts-flash",
} as unknown as OpsModelConfig

const ElDialogStub = {
  props: ["modelValue", "title", "width"],
  template: `<div v-if="modelValue" class="stub-dialog"><slot name="header" /><slot /><slot name="footer" /></div>`,
}
const ElSelectStub = {
  props: ["modelValue", "loading"],
  emits: ["update:modelValue", "change"],
  template: `<select class="stub-select" :value="modelValue" @change="$emit('update:modelValue', $event.target.value); $emit('change', $event.target.value)"><slot /></select>`,
}
const ElOptionStub = {
  props: ["value", "label"],
  emits: ["update:modelValue"],
  template: `<option :value="value">{{ label }}</option>`,
}
const ElInputStub = {
  props: ["modelValue", "size"],
  emits: ["update:modelValue"],
  template: `<input class="stub-input" :value="modelValue" @input="$emit('update:modelValue', $event.target.value)" />`,
}
const ElInputNumberStub = {
  props: ["modelValue"],
  emits: ["update:modelValue"],
  template: `<input class="stub-number" :value="modelValue" @input="$emit('update:modelValue', Number($event.target.value))" />`,
}
const ElSwitchStub = {
  props: ["modelValue"],
  emits: ["update:modelValue"],
  template: `<input type="checkbox" class="stub-switch" :checked="modelValue" @change="$emit('update:modelValue', $event.target.checked)" />`,
}
const DoodleBtnStub = {
  props: ["disabled", "loading"],
  emits: ["click"],
  template: `<button class="stub-btn" :disabled="disabled" @click="$emit('click')"><slot /></button>`,
}
const ElCheckboxGroupStub = {
  name: "ElCheckboxGroup",
  props: ["modelValue"],
  emits: ["update:modelValue"],
  template: `<div class="stub-checkbox-group"><slot /></div>`,
}
const ElCheckboxStub = {
  name: "ElCheckbox",
  props: ["value", "modelValue", "disabled"],
  emits: ["update:modelValue"],
  template: `<label class="stub-checkbox"><input type="checkbox" :checked="modelValue" :disabled="disabled" @change="$emit('update:modelValue', $event.target.checked)" /><slot>{{ value }}</slot></label>`,
}
const ElRadioGroupStub = {
  name: "ElRadioGroup",
  props: ["modelValue"],
  emits: ["update:modelValue"],
  template: `<div class="stub-radio-group"><slot /></div>`,
}
const ElRadioStub = {
  props: ["value"],
  template: `<span class="stub-radio">{{ value }}</span>`,
}
const AppTooltipStub = {
  template: `<span class="stub-tooltip"><slot /></span>`,
}
const AppTableStub = {
  props: ["dataSource"],
  template: `<div class="stub-table"><div v-for="record in dataSource" :key="record.id" class="stub-row"><slot name="cell-actions" :record="record" /></div></div>`,
}

const stubs = {
  "el-dialog": ElDialogStub,
  "el-select": ElSelectStub,
  "el-option": ElOptionStub,
  "el-input": ElInputStub,
  "el-input-number": ElInputNumberStub,
  "el-switch": ElSwitchStub,
  "el-checkbox-group": ElCheckboxGroupStub,
  "el-checkbox": ElCheckboxStub,
  "el-radio-group": ElRadioGroupStub,
  "el-radio": ElRadioStub,
  "AppTooltip": AppTooltipStub,
  "DoodleBtn": DoodleBtnStub,
  "WorkbenchHeader": { template: `<header class="stub-header" />` },
  "AppTable": { template: `<div class="stub-table" />` },
  "EmptyState": true,
  "ErrorState": true,
  "SkeletonCard": true,
}

function field(wrapper: ReturnType<typeof mount>, label: string) {
  const found = wrapper
    .findAll(".sketch-field")
    .find((item) => item.find(".sketch-field__label").text().startsWith(label))
  if (!found) throw new Error(`找不到字段：${label}`)
  return found
}

function checkboxGroup(wrapper: ReturnType<typeof mount>, className: string) {
  const found = wrapper
    .findAllComponents({ name: "ElCheckboxGroup" })
    .find((item) => item.classes().includes(className))
  if (!found) throw new Error(`找不到复选组：${className}`)
  return found
}

function candidateImageToggle(
  wrapper: ReturnType<typeof mount>,
  modelName: string,
): DOMWrapper<Element> {
  const row = wrapper.findAll(".model-quick__row").find((item) => item.text().includes(modelName))
  if (!row) throw new Error(`找不到候选模型：${modelName}`)
  return row.find(".model-quick__image-toggle")
}

function manualImageToggle(wrapper: ReturnType<typeof mount>, index = 0): DOMWrapper<Element> {
  const row = wrapper.findAll(".model-quick__manual-row")[index]
  if (!row) throw new Error(`找不到第 ${index + 1} 个手动模型行`)
  return row.find(".model-quick__image-toggle")
}

function editImageToggle(wrapper: ReturnType<typeof mount>): DOMWrapper<Element> {
  const row = wrapper.find(".model-quick__edit-model")
  if (!row.exists()) throw new Error("找不到编辑模型输入行")
  return row.find(".model-quick__image-toggle")
}

async function setImageSupport(toggle: DOMWrapper<Element>, enabled: boolean) {
  await toggle.find("input").setValue(enabled)
  await nextTick()
}

function isImageSupported(toggle: DOMWrapper<Element>): boolean {
  return (toggle.find("input").element as HTMLInputElement).checked
}

function inputValue(wrapper: ReturnType<typeof mount>, label: string): string {
  return (field(wrapper, label).find("input").element as HTMLInputElement).value
}

function submitButton(wrapper: ReturnType<typeof mount>, text: string) {
  return wrapper.findAll("button").find((item) => item.text() === text)
}

async function mountDialog(config?: OpsModelConfig) {
  const wrapper = mount(ModelQuickCreateDialog, {
    props: config ? { modelValue: true, config } : { modelValue: true },
    global: { stubs },
  })
  await flushPromises()
  return wrapper
}

async function mountConfigs(configs: unknown[]) {
  api.listModelConfigs.mockResolvedValue({
    data: { status: true, data: { configs } },
  })
  const wrapper = mount(ModelConfigs, {
    global: { stubs: { ...stubs, AppTable: AppTableStub } },
  })
  await flushPromises()
  return wrapper
}

async function fillAddressAndKey(wrapper: ReturnType<typeof mount>) {
  await field(wrapper, "API 地址").find("input").setValue("https://gateway.example.test/v1")
  await field(wrapper, "API 密钥").find("input").setValue("sk-test-quick-1234")
}

async function openChatWithCandidates(wrapper: ReturnType<typeof mount>) {
  await fillAddressAndKey(wrapper)
  const fetchButton = wrapper.findAll("button").find((item) => item.text() === "获取可用模型")
  await fetchButton?.trigger("click")
  await flushPromises()
}

beforeEach(() => {
  Object.values(api).forEach((fn) => fn.mockReset())
  api.listModelConfigs.mockResolvedValue({ data: { status: true, data: { configs: [] } } })
  api.discoverQuickModels.mockResolvedValue({
    data: {
      status: true,
      data: {
        models: ["gpt-4.1-mini", "qwen-plus"],
        items: [
          { name: "gpt-4.1-mini", dimensions: null },
          { name: "qwen-plus", dimensions: null },
        ],
        source: "remote",
        reason: "",
      },
    },
  })
  api.createQuickModelConfig.mockResolvedValue({
    data: {
      status: true,
      data: {
        source: { name: "quick-test" },
        configs: [{ id: 1 }, { id: 2 }],
      },
    },
  })
  api.updateQuickModelConfig.mockResolvedValue({
    data: { status: true, data: EDIT_CONFIG },
  })
  api.deleteModelConfig.mockResolvedValue({ data: { status: true, data: {} } })
})

describe("[P0] 快速新建模型弹窗", () => {
  it("新建弹窗只保留精简表单：无解释文案、无文本框占位，厂商名称由用户填写", async () => {
    const wrapper = await mountDialog()
    expect(wrapper.text()).toContain("新建模型")
    expect(submitButton(wrapper, "创建模型")).toBeTruthy()
    expect(wrapper.text()).toContain("厂商名称")
    expect(wrapper.text()).not.toContain("Provider ID")
    expect(wrapper.text()).not.toContain("模型类")
    expect(wrapper.text()).not.toContain("上下文窗口")
    expect(wrapper.text()).not.toContain("输入能力")
    expect(wrapper.text()).not.toContain("语音合成")
    expect(wrapper.text()).not.toContain("实时语音")
    expect(wrapper.text()).not.toContain("支持的输入")
    expect(wrapper.findAll(".model-quick__image-toggle")).toHaveLength(0)
    expect(wrapper.find(".model-quick__capabilities").exists()).toBe(false)

    const labels = wrapper.findAll(".sketch-field__label").map((item) => item.text().trim())
    const providerIndex = labels.findIndex((item) => item.startsWith("厂商名称"))
    const protocolIndex = labels.findIndex((item) => item.startsWith("API 协议"))
    const addressIndex = labels.findIndex((item) => item.startsWith("API 地址"))
    expect(providerIndex).toBeGreaterThanOrEqual(0)
    expect(providerIndex).toBeLessThan(protocolIndex)
    expect(providerIndex).toBeLessThan(addressIndex)

    const providerInput = field(wrapper, "厂商名称").find("input")
    expect(providerInput.attributes("placeholder")).toBeUndefined()
    expect(wrapper.findAll("input.stub-input").every((input) => !input.attributes("placeholder"))).toBe(
      true,
    )
    expect(wrapper.findAll(".model-quick__hint, .model-quick__lead, .model-quick__empty")).toHaveLength(
      0,
    )
    expect(wrapper.text()).not.toContain("连接兼容所选协议")
    expect(wrapper.text()).not.toContain("只写不回显")
    expect(wrapper.text()).not.toContain("填写 API 地址与 API 密钥")
    expect(wrapper.text()).not.toContain("消息格式器")
    expect(inputValue(wrapper, "厂商名称")).toBe("")
    expect(inputValue(wrapper, "API 地址")).toBe("")
    expect(inputValue(wrapper, "API 密钥")).toBe("")
    expect(wrapper.find("details").exists()).toBe(false)
    expect(wrapper.text()).not.toContain("高级参数")
    expect(wrapper.text()).not.toContain("温度")

    expect(wrapper.findAll(".filter-tab").map((item) => item.text())).toEqual(["聊天", "向量"])
    const options = field(wrapper, "API 协议")
      .findAll("option")
      .map((item) => item.text())
    expect(options).toEqual(["OpenAI 兼容", "DashScope", "DeepSeek"])

    await wrapper.find('.filter-tab[data-key="embedding"]').trigger("click")
    await flushPromises()
    const embeddingOptions = field(wrapper, "API 协议")
      .findAll("option")
      .map((item) => item.text())
    expect(embeddingOptions).toEqual(["OpenAI 兼容", "DashScope"])
  })

  it("切换 API 协议不填入或覆盖厂商名称，用户可完全自定义", async () => {
    const wrapper = await mountDialog()
    expect(inputValue(wrapper, "厂商名称")).toBe("")

    await field(wrapper, "API 协议").find("select").setValue("dashscope_credential")
    await flushPromises()
    expect(inputValue(wrapper, "厂商名称")).toBe("")

    await field(wrapper, "厂商名称").find("input").setValue("公司网关")
    await field(wrapper, "API 协议").find("select").setValue("deepseek_credential")
    await flushPromises()
    expect(inputValue(wrapper, "厂商名称")).toBe("公司网关")

    await field(wrapper, "API 协议").find("select").setValue("openai_credential")
    await flushPromises()
    expect(inputValue(wrapper, "厂商名称")).toBe("公司网关")
  })

  it("聊天获取可用模型、多选并提交中文厂商名称", async () => {
    const wrapper = await mountDialog()
    await field(wrapper, "厂商名称").find("input").setValue("公司网关")
    await openChatWithCandidates(wrapper)

    expect(api.discoverQuickModels).toHaveBeenCalledWith({
      credential_type: "openai_credential",
      base_url: "https://gateway.example.test/v1",
      api_key: "sk-test-quick-1234",
      model_kind: "chat",
    })
    expect(wrapper.text()).toContain("gpt-4.1-mini")
    expect(wrapper.text()).toContain("qwen-plus")
    checkboxGroup(wrapper, "model-quick__list").vm.$emit("update:modelValue", [
      "gpt-4.1-mini",
      "qwen-plus",
    ])
    await nextTick()

    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()

    expect(api.createQuickModelConfig).toHaveBeenCalledWith({
      provider: "公司网关",
      credential_type: "openai_credential",
      base_url: "https://gateway.example.test/v1",
      api_key: "sk-test-quick-1234",
      model_kind: "chat",
      model_names: ["gpt-4.1-mini", "qwen-plus"],
      model_input_types: {
        "gpt-4.1-mini": ["text/plain"],
        "qwen-plus": ["text/plain"],
      },
      formatter: "OpenAIGatewayFormatter",
      dimensions: null,
    })
    expect(wrapper.emitted("saved")).toBeTruthy()
  })

  it("消息格式器不再展示，提交值随所选 API 协议自动映射", async () => {
    const wrapper = await mountDialog()
    expect(wrapper.text()).not.toContain("消息格式器")
    expect(wrapper.find(".stub-select option[value='DeepSeekMultiAgentFormatter']").exists()).toBe(
      false,
    )

    await field(wrapper, "厂商名称").find("input").setValue("公司网关")
    await field(wrapper, "API 协议").find("select").setValue("dashscope_credential")
    await flushPromises()
    await openChatWithCandidates(wrapper)
    checkboxGroup(wrapper, "model-quick__list").vm.$emit("update:modelValue", ["gpt-4.1-mini"])
    await nextTick()
    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()

    expect(api.createQuickModelConfig).toHaveBeenCalledWith(
      expect.objectContaining({
        credential_type: "dashscope_credential",
        formatter: "DashScopeMultiAgentFormatter",
      }),
    )
  })

  it("切换 API 协议时自动更新待提交的格式器，向量模型不提交消息格式器", async () => {
    const wrapper = await mountDialog()
    await field(wrapper, "厂商名称").find("input").setValue("公司网关")
    await field(wrapper, "API 协议").find("select").setValue("deepseek_credential")
    await flushPromises()
    await openChatWithCandidates(wrapper)
    checkboxGroup(wrapper, "model-quick__list").vm.$emit("update:modelValue", ["gpt-4.1-mini"])
    await nextTick()
    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()

    expect(api.createQuickModelConfig).toHaveBeenCalledWith(
      expect.objectContaining({
        credential_type: "deepseek_credential",
        formatter: "DeepSeekMultiAgentFormatter",
      }),
    )

    const embedding = await mountDialog()
    await embedding.find('.filter-tab[data-key="embedding"]').trigger("click")
    await flushPromises()
    expect(embedding.text()).not.toContain("消息格式器")
  })

  it("编辑聊天模型时格式器按 API 协议重新映射，不再回显已保存的旧格式器", async () => {
    const wrapper = await mountDialog({
      ...EDIT_CONFIG,
      formatter: "DeepSeekMultiAgentFormatter",
    })
    expect(wrapper.text()).not.toContain("消息格式器")
    await submitButton(wrapper, "保存修改")?.trigger("click")
    await flushPromises()
    expect(api.updateQuickModelConfig).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ formatter: "OpenAIGatewayFormatter" }),
    )
  })

  it("新建模型按每个模型 ID 分别提交支持图片状态", async () => {
    const wrapper = await mountDialog()
    await field(wrapper, "厂商名称").find("input").setValue("公司网关")
    await openChatWithCandidates(wrapper)
    checkboxGroup(wrapper, "model-quick__list").vm.$emit("update:modelValue", [
      "gpt-4.1-mini",
      "qwen-plus",
    ])
    await nextTick()
    expect(candidateImageToggle(wrapper, "gpt-4.1-mini").exists()).toBe(true)
    expect(candidateImageToggle(wrapper, "qwen-plus").exists()).toBe(true)
    expect(candidateImageToggle(wrapper, "gpt-4.1-mini").text()).toBe("图片")
    expect(wrapper.text()).not.toContain("支持图片")
    await setImageSupport(candidateImageToggle(wrapper, "qwen-plus"), true)

    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()

    expect(api.createQuickModelConfig).toHaveBeenCalledWith(
      expect.objectContaining({
        model_names: ["gpt-4.1-mini", "qwen-plus"],
        model_input_types: {
          "gpt-4.1-mini": ["text/plain"],
          "qwen-plus": ["text/plain", "image/*"],
        },
      }),
    )
    const payload = api.createQuickModelConfig.mock.calls[0][0]
    expect(payload.input_types).toBeUndefined()
  })

  it("新建模型不勾支持图片时每个模型仅提交文本输入", async () => {
    const wrapper = await mountDialog()
    await field(wrapper, "厂商名称").find("input").setValue("公司网关")
    await openChatWithCandidates(wrapper)
    checkboxGroup(wrapper, "model-quick__list").vm.$emit("update:modelValue", ["gpt-4.1-mini"])
    await nextTick()

    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()

    expect(api.createQuickModelConfig).toHaveBeenCalledWith(
      expect.objectContaining({
        model_input_types: { "gpt-4.1-mini": ["text/plain"] },
      }),
    )
  })

  it("手动添加多个模型时可分别为每个模型勾选支持图片", async () => {
    const wrapper = await mountDialog()
    await field(wrapper, "厂商名称").find("input").setValue("公司网关")
    await fillAddressAndKey(wrapper)
    await submitButton(wrapper, "＋ 添加模型")?.trigger("click")
    await submitButton(wrapper, "＋ 添加模型")?.trigger("click")
    await nextTick()
    const inputs = wrapper.findAll(".model-quick__manual-row input.stub-input")
    expect(inputs).toHaveLength(2)
    expect((manualImageToggle(wrapper, 0).find("input").element as HTMLInputElement).disabled).toBe(
      true,
    )
    await inputs[0].setValue("text-only-model")
    await inputs[1].setValue("vision-model")
    await nextTick()
    expect((manualImageToggle(wrapper, 0).find("input").element as HTMLInputElement).disabled).toBe(
      false,
    )
    expect(manualImageToggle(wrapper, 0).text()).toBe("图片")
    expect(inputs[0].attributes("placeholder")).toBeUndefined()
    await setImageSupport(manualImageToggle(wrapper, 1), true)

    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()
    expect(api.createQuickModelConfig).toHaveBeenCalledWith(
      expect.objectContaining({
        model_names: ["text-only-model", "vision-model"],
        model_input_types: {
          "text-only-model": ["text/plain"],
          "vision-model": ["text/plain", "image/*"],
        },
      }),
    )
  })

  it("手动添加的模型行使用删除图标按钮，点击后移除对应行", async () => {
    const wrapper = await mountDialog()
    await submitButton(wrapper, "＋ 添加模型")?.trigger("click")
    await submitButton(wrapper, "＋ 添加模型")?.trigger("click")
    await nextTick()
    const inputs = wrapper.findAll(".model-quick__manual-row input.stub-input")
    await inputs[0].setValue("remove-first")
    await inputs[1].setValue("keep-second")
    await nextTick()

    const removeButtons = wrapper.findAll("button.model-quick__remove")
    expect(removeButtons).toHaveLength(2)
    expect(removeButtons[0].text()).toBe("")
    expect(removeButtons[0].attributes("aria-label")).toBe("删除模型")
    expect(removeButtons[0].attributes("title")).toBe("删除模型")
    expect(removeButtons[0].find("svg").exists()).toBe(true)
    expect(wrapper.text()).not.toContain("移除")
    expect(inputs[0].attributes("placeholder")).toBeUndefined()

    await removeButtons[0].trigger("click")
    await nextTick()
    const remaining = wrapper.findAll(".model-quick__manual-row input.stub-input")
    expect(remaining).toHaveLength(1)
    expect((remaining[0].element as HTMLInputElement).value).toBe("keep-second")
    expect(wrapper.findAll(".model-quick__manual-row button.model-quick__remove")).toHaveLength(1)
  })

  it("embedding 选择模型带入维度，缺失或非正整数维度时阻止保存", async () => {
    api.discoverQuickModels.mockResolvedValue({
      data: {
        status: true,
        data: {
          models: ["text-embedding-v4"],
          items: [{ name: "text-embedding-v4", dimensions: 1024 }],
          source: "remote",
          reason: "",
        },
      },
    })
    const wrapper = await mountDialog()
    await field(wrapper, "厂商名称").find("input").setValue("公司网关")
    await wrapper.find('.filter-tab[data-key="embedding"]').trigger("click")
    await flushPromises()
    await openChatWithCandidates(wrapper)

    expect(wrapper.text()).toContain("向量维度")
    expect((field(wrapper, "向量维度").find("input").element as HTMLInputElement).placeholder).toBe(
      "",
    )
    const radioGroup = wrapper.findComponent({ name: "ElRadioGroup" })
    radioGroup.vm.$emit("update:modelValue", "text-embedding-v4")
    await nextTick()
    const dimensionInput = field(wrapper, "向量维度").find("input")
    expect((dimensionInput.element as HTMLInputElement).value).toBe("1024")

    await dimensionInput.setValue("")
    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()
    expect(api.createQuickModelConfig).not.toHaveBeenCalled()

    await dimensionInput.setValue("0")
    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()
    expect(api.createQuickModelConfig).not.toHaveBeenCalled()

    await dimensionInput.setValue("12.5")
    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()
    expect(api.createQuickModelConfig).not.toHaveBeenCalled()

    await dimensionInput.setValue("1024")
    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()
    expect(api.createQuickModelConfig).toHaveBeenCalledWith(
      expect.objectContaining({
        provider: "公司网关",
        model_kind: "embedding",
        model_names: ["text-embedding-v4"],
        model_input_types: { "text-embedding-v4": ["text/plain"] },
        formatter: "",
        dimensions: 1024,
      }),
    )
  })

  it("类型切换清空已加载模型与选择，并关闭支持图片", async () => {
    const wrapper = await mountDialog()
    await openChatWithCandidates(wrapper)
    expect(wrapper.text()).toContain("gpt-4.1-mini")
    await setImageSupport(candidateImageToggle(wrapper, "gpt-4.1-mini"), true)

    await wrapper.find('.filter-tab[data-key="embedding"]').trigger("click")
    await nextTick()
    expect(wrapper.text()).not.toContain("gpt-4.1-mini")
    expect(wrapper.findAll(".model-quick__image-toggle")).toHaveLength(0)
    await submitButton(wrapper, "＋ 添加模型")?.trigger("click")
    await nextTick()
    const manualInput = wrapper.find(".model-quick__manual-list input")
    await manualInput.setValue("gpt-4.1-mini")
    await nextTick()
    expect((manualImageToggle(wrapper).find("input").element as HTMLInputElement).checked).toBe(
      false,
    )
    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()
    expect(api.createQuickModelConfig).not.toHaveBeenCalled()
  })
})

describe("[P0] 模型编辑复用快速弹窗", () => {
  it("编辑聊天模型回填厂商名称、协议、地址、模型名与输入能力并调用快捷更新", async () => {
    const wrapper = await mountDialog(EDIT_CONFIG)
    expect(wrapper.text()).toContain("编辑模型")
    expect(wrapper.text()).not.toContain("创建模型")
    expect(submitButton(wrapper, "保存修改")).toBeTruthy()
    expect(wrapper.text()).toContain("厂商名称")
    expect(wrapper.text()).not.toContain("Provider ID")
    expect(wrapper.findAll(".filter-tab")).toHaveLength(0)
    expect(wrapper.text()).toContain("模型类型：聊天")
    expect(inputValue(wrapper, "厂商名称")).toBe("my-gateway")
    expect((field(wrapper, "API 协议").find("select").element as HTMLSelectElement).value).toBe(
      "openai_credential",
    )
    expect(inputValue(wrapper, "API 地址")).toBe("https://edit.example.test/v1")
    expect(inputValue(wrapper, "API 密钥")).toBe("")
    expect(inputValue(wrapper, "模型名称")).toBe("gpt-4.1-mini")
    expect(wrapper.find("details").exists()).toBe(false)
    expect(wrapper.text()).not.toContain("高级参数")
    expect(wrapper.text()).not.toContain("温度")
    expect(wrapper.find(".model-quick__edit-model").exists()).toBe(true)
    expect(isImageSupported(editImageToggle(wrapper))).toBe(false)
    expect(editImageToggle(wrapper).text()).toBe("图片")
    expect(
      (field(wrapper, "模型名称").find("input").element as HTMLInputElement).placeholder,
    ).toBe("")

    await field(wrapper, "厂商名称").find("input").setValue("公司网关")
    await field(wrapper, "模型名称").find("input").setValue("gpt-4o-mini")
    await setImageSupport(editImageToggle(wrapper), true)
    await submitButton(wrapper, "保存修改")?.trigger("click")
    await flushPromises()

    expect(api.updateQuickModelConfig).toHaveBeenCalledWith(
      7,
      expect.objectContaining({
        provider: "公司网关",
        credential_type: "openai_credential",
        base_url: "https://edit.example.test/v1",
        api_key: "",
        model_kind: "chat",
        model_name: "gpt-4o-mini",
        input_types: ["text/plain", "image/*"],
        dimensions: null,
      }),
    )
    expect(api.createQuickModelConfig).not.toHaveBeenCalled()
    expect(wrapper.emitted("saved")).toBeTruthy()
  })

  it("编辑态可打开支持图片并连同固定文本一起保存", async () => {
    const wrapper = await mountDialog(EDIT_CONFIG)
    expect(isImageSupported(editImageToggle(wrapper))).toBe(false)
    await setImageSupport(editImageToggle(wrapper), true)
    await submitButton(wrapper, "保存修改")?.trigger("click")
    await flushPromises()
    expect(api.updateQuickModelConfig).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ input_types: ["text/plain", "image/*"] }),
    )
  })

  it("编辑向量模型锁定模型类型并回填向量维度", async () => {
    const wrapper = await mountDialog(EMBEDDING_EDIT_CONFIG)
    expect(wrapper.text()).toContain("编辑模型")
    expect(wrapper.findAll(".filter-tab")).toHaveLength(0)
    expect(wrapper.text()).toContain("模型类型：向量")
    expect((field(wrapper, "向量维度").find("input").element as HTMLInputElement).value).toBe(
      "1024",
    )
    expect(isImageSupported(editImageToggle(wrapper))).toBe(false)
  })

  it("模型列表的新建与编辑都打开同一个快速弹窗，历史类型行没有编辑入口", async () => {
    const wrapper = await mountConfigs([EDIT_CONFIG, EMBEDDING_EDIT_CONFIG, LEGACY_TTS_CONFIG])
    const editButtons = wrapper.findAll('button[aria-label="编辑"]')
    expect(editButtons).toHaveLength(2)

    await submitButton(wrapper, "新建模型")?.trigger("click")
    await flushPromises()
    const dialog = wrapper.findComponent(ModelQuickCreateDialog)
    expect(dialog.props("modelValue")).toBe(true)
    expect(dialog.props("config")).toBeNull()

    await editButtons[0].trigger("click")
    await flushPromises()
    expect(dialog.props("modelValue")).toBe(true)
    expect(dialog.props("config")).toEqual(EDIT_CONFIG)
    expect(wrapper.findAllComponents(ModelQuickCreateDialog)).toHaveLength(1)
  })
})

describe("[P0] 模型配置 OCR 回归修复", () => {
  it("发现请求返回前切换类型时丢弃旧响应", async () => {
    let resolveDiscover: (value: unknown) => void = () => undefined
    api.discoverQuickModels.mockImplementation(
      () =>
        new Promise((resolve) => {
          resolveDiscover = resolve
        }),
    )
    const wrapper = await mountDialog()
    await openChatWithCandidates(wrapper)
    expect(api.discoverQuickModels).toHaveBeenCalledTimes(1)

    await wrapper.find('.filter-tab[data-key="embedding"]').trigger("click")
    await flushPromises()
    resolveDiscover({
      data: {
        status: true,
        data: {
          models: ["gpt-4.1-mini"],
          items: [{ name: "gpt-4.1-mini", dimensions: 1024 }],
          source: "remote",
          reason: "",
        },
      },
    })
    await flushPromises()

    expect(wrapper.text()).not.toContain("gpt-4.1-mini")
    expect(wrapper.findAll("button").some((item) => item.text() === "获取可用模型")).toBe(true)
  })

  it("编辑 embedding 获取可用模型保留维度，改选无维度候选时清空维度", async () => {
    api.discoverQuickModels.mockResolvedValue({
      data: {
        status: true,
        data: {
          models: ["text-embedding-v4", "no-dimension-model"],
          items: [
            { name: "text-embedding-v4", dimensions: 1024 },
            { name: "no-dimension-model", dimensions: null },
          ],
          source: "remote",
          reason: "",
        },
      },
    })
    const wrapper = await mountDialog(EMBEDDING_EDIT_CONFIG)
    await field(wrapper, "API 密钥").find("input").setValue("sk-embedding-refresh-1234")
    await submitButton(wrapper, "获取可用模型")?.trigger("click")
    await flushPromises()
    const dimensionInput = field(wrapper, "向量维度").find("input")
    expect((dimensionInput.element as HTMLInputElement).value).toBe("1024")

    const radioGroup = wrapper.findComponent({ name: "ElRadioGroup" })
    radioGroup.vm.$emit("update:modelValue", "no-dimension-model")
    await nextTick()
    expect((dimensionInput.element as HTMLInputElement).value).toBe("")
  })

  it("向量创建改用手动模型 ID 时清空上一个候选带入的维度", async () => {
    api.discoverQuickModels.mockResolvedValue({
      data: {
        status: true,
        data: {
          models: ["text-embedding-v4"],
          items: [{ name: "text-embedding-v4", dimensions: 1024 }],
          source: "remote",
          reason: "",
        },
      },
    })
    const wrapper = await mountDialog()
    await wrapper.find('.filter-tab[data-key="embedding"]').trigger("click")
    await flushPromises()
    await openChatWithCandidates(wrapper)
    wrapper
      .findComponent({ name: "ElRadioGroup" })
      .vm.$emit("update:modelValue", "text-embedding-v4")
    await nextTick()
    const dimensionInput = field(wrapper, "向量维度").find("input")
    expect((dimensionInput.element as HTMLInputElement).value).toBe("1024")

    await submitButton(wrapper, "＋ 添加模型")?.trigger("click")
    await nextTick()
    expect((dimensionInput.element as HTMLInputElement).value).toBe("")
    const manualInput = wrapper.find(".model-quick__manual-list input")
    await manualInput.setValue("my-manual-embedding")
    await nextTick()
    expect((dimensionInput.element as HTMLInputElement).value).toBe("")
  })

  it("编辑历史 input_types 时把 image/png 归一为 image/* 并保留图片能力", async () => {
    const wrapper = await mountDialog({
      ...EDIT_CONFIG,
      input_types: ["text/plain", "image/png"],
    })
    expect(isImageSupported(editImageToggle(wrapper))).toBe(true)

    await submitButton(wrapper, "保存修改")?.trigger("click")
    await flushPromises()
    expect(api.updateQuickModelConfig).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ input_types: ["text/plain", "image/*"] }),
    )
  })

  it("编辑历史非标准 MIME 时保留其余输入类型", async () => {
    const wrapper = await mountDialog({
      ...EDIT_CONFIG,
      input_types: ["text/plain", "image/png", "audio/wav"],
    })
    expect(isImageSupported(editImageToggle(wrapper))).toBe(true)

    await submitButton(wrapper, "保存修改")?.trigger("click")
    await flushPromises()
    expect(api.updateQuickModelConfig).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ input_types: ["text/plain", "image/*", "audio/wav"] }),
    )
  })

  it("编辑遗留空地址配置只改展示名时允许保存", async () => {
    const wrapper = await mountDialog({
      ...EDIT_CONFIG,
      base_url: "",
      connection: {},
    })
    await field(wrapper, "厂商名称").find("input").setValue("新网关")
    await submitButton(wrapper, "保存修改")?.trigger("click")
    await flushPromises()
    expect(api.updateQuickModelConfig).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ provider: "新网关", base_url: "" }),
    )
  })

  it("重开编辑弹窗时沿用自己的厂商名称，不被上一次输入或 API 协议覆盖", async () => {
    const wrapper = await mountDialog()
    await field(wrapper, "厂商名称").find("input").setValue("临时厂商")
    await field(wrapper, "API 协议").find("select").setValue("deepseek_credential")
    await flushPromises()
    expect(inputValue(wrapper, "厂商名称")).toBe("临时厂商")

    await wrapper.setProps({
      modelValue: true,
      config: { ...EDIT_CONFIG, provider: "我的自定义网关" },
    })
    await flushPromises()
    expect(inputValue(wrapper, "厂商名称")).toBe("我的自定义网关")
    await field(wrapper, "API 协议").find("select").setValue("dashscope_credential")
    await flushPromises()
    expect(inputValue(wrapper, "厂商名称")).toBe("我的自定义网关")
  })

  it("重新获取可用模型时保留手动添加的模型 ID", async () => {
    const wrapper = await mountDialog()
    await field(wrapper, "API 地址").find("input").setValue("https://gateway.example.test/v1")
    await field(wrapper, "API 密钥").find("input").setValue("sk-test-quick-1234")
    await submitButton(wrapper, "＋ 添加模型")?.trigger("click")
    await nextTick()
    const manualInput = wrapper.find(".model-quick__manual-list input")
    await manualInput.setValue("my-manual-model")
    await nextTick()

    await submitButton(wrapper, "获取可用模型")?.trigger("click")
    await flushPromises()

    expect(
      (wrapper.find(".model-quick__manual-list input").element as HTMLInputElement).value,
    ).toBe("my-manual-model")
    expect(wrapper.text()).toContain("gpt-4.1-mini")
  })

  it("编辑态切换 API 协议未填写新密钥时前端直接阻止保存", async () => {
    const wrapper = await mountDialog(EDIT_CONFIG)
    await field(wrapper, "API 协议").find("select").setValue("dashscope_credential")
    await flushPromises()
    await submitButton(wrapper, "保存修改")?.trigger("click")
    await flushPromises()
    expect(api.updateQuickModelConfig).not.toHaveBeenCalled()
  })

  it("编辑 embedding 重命名模型时不清空已回填的维度", async () => {
    const wrapper = await mountDialog(EMBEDDING_EDIT_CONFIG)
    const dimensionInput = field(wrapper, "向量维度").find("input")
    expect((dimensionInput.element as HTMLInputElement).value).toBe("1024")

    await field(wrapper, "模型名称").find("input").setValue("text-embedding-v5")
    await nextTick()

    expect((dimensionInput.element as HTMLInputElement).value).toBe("1024")
  })

  it("向量创建手动填写模型 ID 后修改模型名不清空已输入维度", async () => {
    const wrapper = await mountDialog()
    await wrapper.find('.filter-tab[data-key="embedding"]').trigger("click")
    await flushPromises()
    await submitButton(wrapper, "＋ 添加模型")?.trigger("click")
    await nextTick()
    const manualInput = wrapper.find(".model-quick__manual-list input")
    await manualInput.setValue("manual-embed")
    await nextTick()
    const dimensionInput = field(wrapper, "向量维度").find("input")
    await dimensionInput.setValue("2048")

    await manualInput.setValue("manual-embed-v2")
    await nextTick()

    expect((dimensionInput.element as HTMLInputElement).value).toBe("2048")
  })

  it("重新发现保留手动 embedding 模型与已输入维度，并可按返回卡片补齐", async () => {
    api.discoverQuickModels
      .mockResolvedValueOnce({
        data: {
          status: true,
          data: {
            models: ["other-embed"],
            items: [{ name: "other-embed", dimensions: 512 }],
            source: "remote",
            reason: "",
          },
        },
      })
      .mockResolvedValueOnce({
        data: {
          status: true,
          data: {
            models: ["manual-embed"],
            items: [{ name: "manual-embed", dimensions: 4096 }],
            source: "remote",
            reason: "",
          },
        },
      })
    const wrapper = await mountDialog()
    await wrapper.find('.filter-tab[data-key="embedding"]').trigger("click")
    await flushPromises()
    await fillAddressAndKey(wrapper)
    await submitButton(wrapper, "＋ 添加模型")?.trigger("click")
    await nextTick()
    const manualInput = wrapper.find(".model-quick__manual-list input")
    await manualInput.setValue("manual-embed")
    await nextTick()
    const dimensionInput = field(wrapper, "向量维度").find("input")
    await dimensionInput.setValue("2048")

    await submitButton(wrapper, "获取可用模型")?.trigger("click")
    await flushPromises()
    expect(
      (wrapper.find(".model-quick__manual-list input").element as HTMLInputElement).value,
    ).toBe("manual-embed")
    expect((dimensionInput.element as HTMLInputElement).value).toBe("2048")

    await submitButton(wrapper, "获取可用模型")?.trigger("click")
    await flushPromises()
    expect(
      (wrapper.find(".model-quick__manual-list input").element as HTMLInputElement).value,
    ).toBe("manual-embed")
    expect((dimensionInput.element as HTMLInputElement).value).toBe("4096")
  })
})
