import { beforeEach, describe, expect, it, vi } from "vitest"
import { flushPromises, mount } from "@vue/test-utils"
import { nextTick } from "vue"

const api = vi.hoisted(() => ({
  listModelConfigs: vi.fn(),
  listCredentialOptions: vi.fn(),
  getQuickModelCatalog: vi.fn(),
  discoverQuickModels: vi.fn(),
  createQuickModelConfig: vi.fn(),
  updateQuickModelConfig: vi.fn(),
  deleteModelConfig: vi.fn(),
}))

vi.mock("@/modules/ops-console/api", () => api)

import ModelConfigs from "@/modules/ops-console/model-configs.vue"
import ModelParamsPanel from "@/modules/ops-console/components/ModelParamsPanel.vue"
import ModelQuickCreateDialog from "@/modules/ops-console/components/ModelQuickCreateDialog.vue"
import type { OpsCredentialOption, OpsModelConfig } from "@/modules/ops-console/types"

const CREDENTIALS: OpsCredentialOption[] = [
  {
    type: "openai_credential",
    label: "OpenAI API",
    description: "",
    api_key_required: true,
    kinds: ["chat", "embedding"],
    fields: [
      {
        name: "base_url",
        label: "Base URL",
        type: "string",
        default: "",
        description: "",
        required: true,
      },
    ],
  },
  {
    type: "dashscope_credential",
    label: "DashScope API",
    description: "",
    api_key_required: true,
    kinds: ["chat", "embedding"],
    fields: [
      {
        name: "base_url",
        label: "Base URL",
        type: "string",
        default: "",
        description: "",
        required: true,
      },
    ],
  },
  {
    type: "deepseek_credential",
    label: "DeepSeek API",
    description: "",
    api_key_required: true,
    kinds: ["chat"],
    fields: [
      {
        name: "base_url",
        label: "Base URL",
        type: "string",
        default: "",
        description: "",
        required: true,
      },
    ],
  },
  {
    type: "ollama_credential",
    label: "Ollama API",
    description: "",
    api_key_required: false,
    kinds: ["chat", "embedding"],
    fields: [
      {
        name: "host",
        label: "Host",
        type: "string",
        default: "",
        description: "",
        required: false,
      },
    ],
  },
]

const CHAT_SCHEMA = {
  type: "object",
  properties: {
    temperature: { type: "number", title: "温度" },
    top_p: { type: "number", title: "top_p" },
    max_tokens: { type: "integer", title: "最大输出 token" },
    thinking_enable: { type: "boolean", title: "Thinking" },
  },
}

const CHAT_CATALOG = {
  credential_type: "openai_credential",
  model_kind: "chat",
  model_classes: [
    {
      model_class: "openai_chat",
      default_parameter_schema: CHAT_SCHEMA,
      models: [
        {
          name: "gpt-4.1-mini",
          label: "GPT-4.1 mini",
          status: "active",
          model_class: "openai_chat",
          input_types: ["text/plain"],
          output_types: ["text/plain"],
          context_size: 128000,
          dimensions: null,
          parameter_schema: CHAT_SCHEMA,
        },
        {
          name: "qwen-plus",
          label: "Qwen Plus",
          status: "active",
          model_class: "openai_chat",
          input_types: ["text/plain"],
          output_types: ["text/plain"],
          context_size: 128000,
          dimensions: null,
          parameter_schema: CHAT_SCHEMA,
        },
      ],
    },
  ],
}

const EMBEDDING_CATALOG = {
  credential_type: "dashscope_credential",
  model_kind: "embedding",
  model_classes: [
    {
      model_class: "dashscope_embedding",
      default_parameter_schema: { type: "object", properties: {} },
      models: [
        {
          name: "text-embedding-v4",
          label: "Text Embedding v4",
          status: "active",
          model_class: "dashscope_embedding",
          input_types: ["text/plain"],
          output_types: ["application/x-embedding"],
          context_size: 8192,
          dimensions: 1024,
          parameter_schema: { type: "object", properties: {} },
        },
      ],
    },
  ],
}

const EDIT_CONFIG: OpsModelConfig = {
  id: 7,
  provider: "my-gateway",
  source: "quick-edit",
  credential_type: "openai_credential",
  connection: { base_url: "https://edit.example.test/v1" },
  model_class: "openai_chat",
  model_kind: "chat",
  parameters: { temperature: 0.4, max_tokens: 512 },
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
  parameters: {},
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
  parameters: {},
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
  props: ["value"],
  template: `<span class="stub-checkbox"><slot>{{ value }}</slot></span>`,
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
  api.getQuickModelCatalog.mockImplementation((_credential: string, kind: string) =>
    Promise.resolve({
      data: {
        status: true,
        data: kind === "embedding" ? EMBEDDING_CATALOG : CHAT_CATALOG,
      },
    }),
  )
  api.listCredentialOptions.mockResolvedValue({
    data: { status: true, data: { credentials: CREDENTIALS } },
  })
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
  it("新建弹窗使用厂商名称与可自定义占位文案，只有两类与两类输入", async () => {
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
    expect(wrapper.text()).toContain("支持的输入")
    expect(wrapper.findAll(".stub-checkbox").map((item) => item.text())).toEqual(["文本", "图片"])
    expect(checkboxGroup(wrapper, "model-quick__input-options").props("modelValue")).toEqual([
      "text/plain",
    ])

    const labels = wrapper.findAll(".sketch-field__label").map((item) => item.text().trim())
    const providerIndex = labels.findIndex((item) => item.startsWith("厂商名称"))
    const protocolIndex = labels.findIndex((item) => item.startsWith("API 协议"))
    const addressIndex = labels.findIndex((item) => item.startsWith("API 地址"))
    expect(providerIndex).toBeGreaterThanOrEqual(0)
    expect(providerIndex).toBeLessThan(protocolIndex)
    expect(providerIndex).toBeLessThan(addressIndex)

    const providerInput = field(wrapper, "厂商名称").find("input")
    expect(providerInput.attributes("placeholder")).toContain("按 API 协议自动填入")
    expect(providerInput.attributes("placeholder")).toContain("可自定义")
    expect(inputValue(wrapper, "厂商名称")).toBe("openai")
    expect(inputValue(wrapper, "API 地址")).toBe("")
    expect(inputValue(wrapper, "API 密钥")).toBe("")
    expect((wrapper.find("details").element as HTMLDetailsElement).open).toBe(false)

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

  it("切换 API 协议自动填入默认厂商名称，中文自定义值不被覆盖", async () => {
    const wrapper = await mountDialog()
    expect(inputValue(wrapper, "厂商名称")).toBe("openai")

    await field(wrapper, "API 协议").find("select").setValue("dashscope_credential")
    await flushPromises()
    expect(inputValue(wrapper, "厂商名称")).toBe("dashscope")

    await field(wrapper, "厂商名称").find("input").setValue("公司网关")
    await field(wrapper, "API 协议").find("select").setValue("deepseek_credential")
    await flushPromises()
    expect(inputValue(wrapper, "厂商名称")).toBe("公司网关")
  })

  it("聊天获取可用模型、多选并提交中文厂商名称与参数", async () => {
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
      input_types: ["text/plain"],
      dimensions: null,
      parameters: {},
    })
    expect(wrapper.emitted("saved")).toBeTruthy()
  })

  it("新建模型可追加勾选图片并按声明提交 input_types", async () => {
    const wrapper = await mountDialog()
    await openChatWithCandidates(wrapper)
    checkboxGroup(wrapper, "model-quick__list").vm.$emit("update:modelValue", ["gpt-4.1-mini"])
    await nextTick()
    checkboxGroup(wrapper, "model-quick__input-options").vm.$emit("update:modelValue", [
      "text/plain",
      "image/*",
    ])
    await nextTick()

    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()

    expect(api.createQuickModelConfig).toHaveBeenCalledWith(
      expect.objectContaining({
        model_names: ["gpt-4.1-mini"],
        input_types: ["text/plain", "image/*"],
      }),
    )
  })

  it("新建模型取消全部输入勾选时阻止保存", async () => {
    const wrapper = await mountDialog()
    await openChatWithCandidates(wrapper)
    checkboxGroup(wrapper, "model-quick__list").vm.$emit("update:modelValue", ["gpt-4.1-mini"])
    checkboxGroup(wrapper, "model-quick__input-options").vm.$emit("update:modelValue", [])
    await nextTick()

    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()

    expect(api.createQuickModelConfig).not.toHaveBeenCalled()
  })

  it("高级参数默认收起，按 AgentScope schema 渲染并随创建提交", async () => {
    const wrapper = await mountDialog()
    const details = wrapper.find("details")
    expect(details.exists()).toBe(true)
    expect((details.element as HTMLDetailsElement).open).toBe(false)
    expect(wrapper.findComponent(ModelParamsPanel).props("schema")).toEqual(CHAT_SCHEMA)
    expect(wrapper.text()).toContain("温度")

    await field(wrapper, "温度").find("input.stub-number").setValue("0.3")
    await openChatWithCandidates(wrapper)
    checkboxGroup(wrapper, "model-quick__list").vm.$emit("update:modelValue", ["gpt-4.1-mini"])
    await nextTick()
    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()

    expect(api.createQuickModelConfig).toHaveBeenCalledWith(
      expect.objectContaining({
        provider: "openai",
        parameters: { temperature: 0.3 },
      }),
    )
  })

  it("向量类型的高级参数不显示聊天参数", async () => {
    const wrapper = await mountDialog()
    expect(wrapper.text()).toContain("温度")
    await wrapper.find('.filter-tab[data-key="embedding"]').trigger("click")
    await flushPromises()

    expect(wrapper.findComponent(ModelParamsPanel).props("schema")).toEqual({
      type: "object",
      properties: {},
    })
    expect(wrapper.findComponent(ModelParamsPanel).text()).toContain("当前模型没有额外参数")
    expect(wrapper.text()).not.toContain("温度")
    expect(wrapper.text()).not.toContain("最大输出 token")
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
    await wrapper.find('.filter-tab[data-key="embedding"]').trigger("click")
    await flushPromises()
    await openChatWithCandidates(wrapper)

    expect(wrapper.text()).toContain("向量维度")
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
        provider: "openai",
        model_kind: "embedding",
        model_names: ["text-embedding-v4"],
        input_types: ["text/plain"],
        dimensions: 1024,
        parameters: {},
      }),
    )
  })

  it("类型切换清空已加载模型与选择，输入能力重置为仅文本", async () => {
    const wrapper = await mountDialog()
    await openChatWithCandidates(wrapper)
    expect(wrapper.text()).toContain("gpt-4.1-mini")
    checkboxGroup(wrapper, "model-quick__input-options").vm.$emit("update:modelValue", [
      "text/plain",
      "image/*",
    ])
    await nextTick()

    await wrapper.find('.filter-tab[data-key="embedding"]').trigger("click")
    await nextTick()
    expect(wrapper.text()).not.toContain("gpt-4.1-mini")
    expect(checkboxGroup(wrapper, "model-quick__input-options").props("modelValue")).toEqual([
      "text/plain",
    ])
    await submitButton(wrapper, "创建模型")?.trigger("click")
    await flushPromises()
    expect(api.createQuickModelConfig).not.toHaveBeenCalled()
  })

  it("固定取目录默认实现，不因模型只存在于其它实现而切换参数 schema", async () => {
    const defaultSchema = {
      type: "object",
      properties: { temperature: { type: "number", title: "温度" } },
    }
    const otherSchema = {
      type: "object",
      properties: { reasoning_effort: { type: "string", title: "推理强度" } },
    }
    const multiClassCatalog = {
      credential_type: "openai_credential",
      model_kind: "chat",
      model_classes: [
        {
          model_class: "openai_chat",
          default_parameter_schema: defaultSchema,
          models: [
            {
              name: "gpt-4.1-mini",
              model_class: "openai_chat",
              parameter_schema: defaultSchema,
              input_types: ["text/plain"],
              dimensions: null,
            },
          ],
        },
        {
          model_class: "openai_response",
          default_parameter_schema: otherSchema,
          models: [
            {
              name: "response-only-model",
              model_class: "openai_response",
              parameter_schema: otherSchema,
              input_types: ["text/plain"],
              dimensions: null,
            },
          ],
        },
      ],
    }
    api.getQuickModelCatalog.mockResolvedValue({
      data: { status: true, data: multiClassCatalog },
    })
    api.discoverQuickModels.mockResolvedValue({
      data: {
        status: true,
        data: {
          models: ["response-only-model"],
          items: [{ name: "response-only-model", dimensions: null }],
          source: "remote",
          reason: "",
        },
      },
    })
    const wrapper = await mountDialog()
    await openChatWithCandidates(wrapper)
    checkboxGroup(wrapper, "model-quick__list").vm.$emit("update:modelValue", [
      "response-only-model",
    ])
    await nextTick()

    const schema = wrapper.findComponent(ModelParamsPanel).props("schema")
    expect(schema).toEqual(defaultSchema)
    expect(schema).not.toEqual(otherSchema)
    expect(wrapper.text()).not.toContain("推理强度")
  })
})

describe("[P0] 模型编辑复用快速弹窗", () => {
  it("编辑聊天模型回填厂商名称、协议、地址、模型名、输入能力与参数并调用快捷更新", async () => {
    const wrapper = await mountDialog(EDIT_CONFIG)
    expect(wrapper.text()).toContain("编辑模型")
    expect(wrapper.text()).not.toContain("创建模型")
    expect(submitButton(wrapper, "保存修改")).toBeTruthy()
    expect(wrapper.text()).toContain("厂商名称")
    expect(wrapper.text()).not.toContain("Provider ID")
    expect(wrapper.findAll(".filter-tab")).toHaveLength(0)
    expect(wrapper.text()).toContain("模型类型：聊天")
    expect(wrapper.text()).toContain("不可切换")
    expect(inputValue(wrapper, "厂商名称")).toBe("my-gateway")
    expect((field(wrapper, "API 协议").find("select").element as HTMLSelectElement).value).toBe(
      "openai_credential",
    )
    expect(inputValue(wrapper, "API 地址")).toBe("https://edit.example.test/v1")
    expect(inputValue(wrapper, "API 密钥")).toBe("")
    expect(inputValue(wrapper, "模型名称")).toBe("gpt-4.1-mini")
    expect(wrapper.findComponent(ModelParamsPanel).props("parameters")).toEqual({
      temperature: 0.4,
      max_tokens: 512,
    })
    expect((wrapper.find("details").element as HTMLDetailsElement).open).toBe(false)
    expect(wrapper.find(".model-quick__capabilities").exists()).toBe(true)
    expect(checkboxGroup(wrapper, "model-quick__input-options").props("modelValue")).toEqual([
      "text/plain",
    ])

    await field(wrapper, "厂商名称").find("input").setValue("公司网关")
    await field(wrapper, "模型名称").find("input").setValue("gpt-4o-mini")
    checkboxGroup(wrapper, "model-quick__input-options").vm.$emit("update:modelValue", [
      "text/plain",
      "image/*",
    ])
    await nextTick()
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
        parameters: { temperature: 0.4, max_tokens: 512 },
        dimensions: null,
      }),
    )
    expect(api.createQuickModelConfig).not.toHaveBeenCalled()
    expect(wrapper.emitted("saved")).toBeTruthy()
  })

  it("编辑态可修改输入能力，空能力阻止保存", async () => {
    const wrapper = await mountDialog(EDIT_CONFIG)
    expect(checkboxGroup(wrapper, "model-quick__input-options").props("modelValue")).toEqual([
      "text/plain",
    ])

    checkboxGroup(wrapper, "model-quick__input-options").vm.$emit("update:modelValue", [])
    await nextTick()
    await submitButton(wrapper, "保存修改")?.trigger("click")
    await flushPromises()
    expect(api.updateQuickModelConfig).not.toHaveBeenCalled()

    checkboxGroup(wrapper, "model-quick__input-options").vm.$emit("update:modelValue", ["image/*"])
    await nextTick()
    await submitButton(wrapper, "保存修改")?.trigger("click")
    await flushPromises()
    expect(api.updateQuickModelConfig).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ input_types: ["image/*"] }),
    )
  })

  it("编辑向量模型锁定模型类型并回填向量维度", async () => {
    const wrapper = await mountDialog(EMBEDDING_EDIT_CONFIG)
    expect(wrapper.text()).toContain("编辑模型")
    expect(wrapper.findAll(".filter-tab")).toHaveLength(0)
    expect(wrapper.text()).toContain("模型类型：向量")
    expect(wrapper.text()).toContain("不可切换")
    expect((field(wrapper, "向量维度").find("input").element as HTMLInputElement).value).toBe(
      "1024",
    )
    expect(checkboxGroup(wrapper, "model-quick__input-options").props("modelValue")).toEqual([
      "text/plain",
    ])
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
  it("编辑非默认实现时按配置的 model_class 请求参数目录与 schema", async () => {
    const responseSchema = {
      type: "object",
      properties: {
        reasoning_effort: { type: "string", title: "推理强度" },
      },
    }
    const responseCatalog = {
      credential_type: "openai_credential",
      model_kind: "chat",
      model_classes: [
        {
          model_class: "openai_response",
          default_parameter_schema: responseSchema,
          models: [
            {
              name: "gpt-4.1-mini",
              model_class: "openai_response",
              parameter_schema: responseSchema,
              input_types: ["text/plain"],
              dimensions: null,
            },
          ],
        },
      ],
    }
    api.getQuickModelCatalog.mockImplementation(
      (_credential: string, _kind: string, modelClass?: string) =>
        Promise.resolve({
          data: {
            status: true,
            data: modelClass === "openai_response" ? responseCatalog : CHAT_CATALOG,
          },
        }),
    )
    const wrapper = await mountDialog({
      ...EDIT_CONFIG,
      model_class: "openai_response",
      parameters: { reasoning_effort: "high" },
    })

    expect(api.getQuickModelCatalog).toHaveBeenCalledWith(
      "openai_credential",
      "chat",
      "openai_response",
    )
    expect(wrapper.findComponent(ModelParamsPanel).props("schema")).toEqual(responseSchema)

    const created = await mountDialog()
    expect(created.text()).toContain("新建模型")
    expect(
      api.getQuickModelCatalog.mock.calls.some(
        (call) => call[0] === "openai_credential" && call[1] === "chat" && call[2] === undefined,
      ),
    ).toBe(true)
  })

  it("历史非法 model_class 的目录请求失败时回退默认目录", async () => {
    api.getQuickModelCatalog.mockImplementation(
      (_credential: string, kind: string, modelClass?: string) =>
        modelClass
          ? Promise.reject(new Error("unknown model class"))
          : Promise.resolve({
              data: {
                status: true,
                data: kind === "embedding" ? EMBEDDING_CATALOG : CHAT_CATALOG,
              },
            }),
    )
    const wrapper = await mountDialog({
      ...EDIT_CONFIG,
      model_class: "legacy_removed_class",
    })
    await flushPromises()

    expect(api.getQuickModelCatalog).toHaveBeenCalledWith(
      "openai_credential",
      "chat",
      "legacy_removed_class",
    )
    expect(
      api.getQuickModelCatalog.mock.calls.some(
        (call) => call[0] === "openai_credential" && call[1] === "chat" && call[2] === undefined,
      ),
    ).toBe(true)
    expect(wrapper.findComponent(ModelParamsPanel).props("schema")).toEqual(CHAT_SCHEMA)
  })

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
    expect(checkboxGroup(wrapper, "model-quick__input-options").props("modelValue")).toEqual([
      "text/plain",
      "image/*",
    ])

    await submitButton(wrapper, "保存修改")?.trigger("click")
    await flushPromises()
    expect(api.updateQuickModelConfig).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ input_types: ["text/plain", "image/*"] }),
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

  it("重开编辑弹窗时不被上一次协议的默认厂商覆盖自定义名称", async () => {
    const wrapper = await mountDialog()
    await field(wrapper, "API 协议").find("select").setValue("deepseek_credential")
    await flushPromises()
    expect(inputValue(wrapper, "厂商名称")).toBe("deepseek")

    await wrapper.setProps({
      modelValue: true,
      config: { ...EDIT_CONFIG, provider: "deepseek" },
    })
    await flushPromises()
    expect(inputValue(wrapper, "厂商名称")).toBe("deepseek")
  })

  it("重新打开编辑弹窗时保留已保存的高级参数", async () => {
    const wrapper = await mountDialog()
    await flushPromises()
    await wrapper.setProps({ modelValue: true, config: EDIT_CONFIG })
    await flushPromises()

    expect(wrapper.findComponent(ModelParamsPanel).props("parameters")).toEqual({
      temperature: 0.4,
      max_tokens: 512,
    })
    await submitButton(wrapper, "保存修改")?.trigger("click")
    await flushPromises()
    expect(api.updateQuickModelConfig).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ parameters: { temperature: 0.4, max_tokens: 512 } }),
    )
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
