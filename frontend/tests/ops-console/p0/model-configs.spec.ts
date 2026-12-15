import { beforeEach, describe, expect, it, vi } from "vitest"
import { flushPromises, mount } from "@vue/test-utils"
import type { DOMWrapper } from "@vue/test-utils"
import {
  defaultSourceForKind,
  modelKindLabel,
  normalizeSource,
  OPS_MODEL_COLUMNS,
  OPS_SOURCE_COLUMNS,
  sourcesForKind,
} from "@/modules/ops-console/constants"
import type { OpsModelSource } from "@/modules/ops-console/types"

const api = vi.hoisted(() => ({
  listModelConfigs: vi.fn(),
  listModelSources: vi.fn(),
  listCredentialOptions: vi.fn(),
  getModelCatalog: vi.fn(),
  createModelSource: vi.fn(),
  updateModelSource: vi.fn(),
  deleteModelSource: vi.fn(),
  createModelConfig: vi.fn(),
  updateModelConfig: vi.fn(),
  deleteModelConfig: vi.fn(),
  discoverModelNames: vi.fn(),
}))

vi.mock("@/modules/ops-console/api", () => api)

import ModelConfigs from "@/modules/ops-console/model-configs.vue"
import ModelEditorDialog from "@/modules/ops-console/components/ModelEditorDialog.vue"
import ModelParamsPanel from "@/modules/ops-console/components/ModelParamsPanel.vue"

const SOURCES: OpsModelSource[] = [
  {
    id: 1,
    name: "DASHSCOPE",
    credential_type: "dashscope_credential",
    api_key_env: "DASHSCOPE_API_KEY",
    connection: { base_url: "https://dashscope.aliyuncs.com/compatible-mode/v1" },
    kinds: ["chat", "tts", "asr", "realtime", "embedding"],
    sort_order: 0,
  },
  {
    id: 2,
    name: "DEEPSEEK",
    credential_type: "deepseek_credential",
    api_key_env: "DEEPSEEK_API_KEY",
    connection: { base_url: "https://api.deepseek.com" },
    kinds: ["chat"],
    sort_order: 1,
  },
  {
    id: 3,
    name: "TESTLLM",
    credential_type: "openai_credential",
    api_key_env: "OPENAI_API_KEY",
    connection: { base_url: "https://test-llm.lanjingerp.com/v1" },
    kinds: ["chat", "asr"],
    sort_order: 2,
  },
]

const CATALOG = {
  credential_type: "openai_credential",
  model_kind: "chat",
  model_classes: [
    {
      model_class: "openai_chat",
      default_parameter_schema: {
        type: "object",
        properties: {
          temperature: { title: "温度", type: "number" },
          top_p: { title: "top_p", type: "number" },
          max_tokens: { title: "最大输出 token", type: "integer" },
          thinking_enable: { title: "Thinking", type: "boolean" },
          parallel_tool_calls: {
            title: "Parallel Tool Calls",
            type: "boolean",
            default: true,
          },
        },
      },
      models: [
        {
          name: "qwen4-max",
          label: "Qwen4 Max",
          status: "active",
          model_class: "openai_chat",
          input_types: ["text/plain", "image/png"],
          output_types: ["text/plain"],
          context_size: 128000,
          dimensions: null,
          parameter_schema: {
            type: "object",
            properties: {
              temperature: { title: "温度", type: "number" },
              top_p: { title: "top_p", type: "number" },
              max_tokens: { title: "最大输出 token", type: "integer" },
              thinking_enable: { title: "Thinking", type: "boolean" },
              parallel_tool_calls: {
                title: "Parallel Tool Calls",
                type: "boolean",
                default: true,
              },
            },
          },
        },
      ],
    },
  ],
}

const ElDrawerStub = {
  props: ["modelValue", "title"],
  template: `<div v-if="modelValue" class="stub-drawer"><slot /><slot name="footer" /></div>`,
}

const ElDialogStub = {
  props: ["modelValue", "title", "width"],
  template: `<div v-if="modelValue" class="stub-dialog"><slot name="header" /><slot /><slot name="footer" /></div>`,
}

const ElSelectStub = {
  props: ["modelValue", "loading"],
  emits: ["update:modelValue"],
  template: `<select class="stub-select" :value="modelValue" @change="$emit('update:modelValue', $event.target.value)"><slot /></select>`,
}

const ElOptionStub = {
  props: ["value", "label"],
  template: `<option :value="value">{{ label }}</option>`,
}

const ElInputStub = {
  props: ["modelValue", "size"],
  emits: ["update:modelValue"],
  template: `<input class="stub-input" :value="modelValue" @input="$emit('update:modelValue', $event.target.value)" />`,
}

const DoodleBtnStub = {
  emits: ["click"],
  template: `<button class="stub-btn" @click="$emit('click')"><slot /></button>`,
}

const stubs = {
  "el-drawer": ElDrawerStub,
  "el-dialog": ElDialogStub,
  "el-select": ElSelectStub,
  "el-option": ElOptionStub,
  "el-input": ElInputStub,
  "el-dropdown": { template: `<div class="stub-dropdown"><slot /><slot name="dropdown" /></div>` },
  "el-dropdown-menu": { template: `<div class="stub-dropdown-menu"><slot /></div>` },
  "el-dropdown-item": { template: `<div class="stub-dropdown-item"><slot /></div>` },
  "DoodleBtn": DoodleBtnStub,
  "WorkbenchHeader": { template: `<header class="stub-header" />` },
  "AppTable": { template: `<div class="stub-table" />` },
  "EmptyState": true,
  "ErrorState": true,
  "SkeletonCard": true,
}

function fieldByLabel(wrapper: ReturnType<typeof mount>, label: string): DOMWrapper<Element> {
  const field = wrapper
    .findAll(".sketch-field")
    .find((item) => item.find(".sketch-field__label").text().startsWith(label))
  if (!field) throw new Error(`找不到字段：${label}`)
  return field
}

function optionValues(field: DOMWrapper<Element>) {
  return field.findAll("option").map((item) => (item.element as HTMLOptionElement).value)
}

function optionLabels(field: DOMWrapper<Element>) {
  return field.findAll("option").map((item) => item.text())
}

function selectedValue(field: DOMWrapper<Element>) {
  return (field.find("select").element as HTMLSelectElement).value
}

async function openCreateDrawer(sources = SOURCES) {
  api.listModelSources.mockResolvedValue({
    data: { status: true, data: { sources } },
  })
  const wrapper = mount(ModelConfigs, { global: { stubs } })
  await flushPromises()
  const createButton = wrapper.findAll("button").find((item) => item.text() === "新建模型")
  if (!createButton) throw new Error("找不到新建模型按钮")
  await createButton.trigger("click")
  await flushPromises()
  return wrapper
}

beforeEach(() => {
  Object.values(api).forEach((fn) => fn.mockReset())
  api.listModelConfigs.mockResolvedValue({
    data: { status: true, data: { configs: [] } },
  })
  api.listModelSources.mockResolvedValue({
    data: { status: true, data: { sources: SOURCES } },
  })
  api.getModelCatalog.mockResolvedValue({
    data: { status: true, data: CATALOG },
  })
  api.listCredentialOptions.mockResolvedValue({
    data: { status: true, data: { credentials: [] } },
  })
  api.discoverModelNames.mockResolvedValue({
    data: { status: true, data: { models: ["deepseek-chat"], source: "remote", reason: "" } },
  })
})

describe("[P0] 模型类型与来源映射", () => {
  it("聊天支持三家，实时语音、语音合成与向量只支持 DASHSCOPE，语音识别支持 DASHSCOPE 与 TESTLLM", () => {
    expect(sourcesForKind(SOURCES, "chat").map((item) => item.name)).toEqual([
      "DASHSCOPE",
      "DEEPSEEK",
      "TESTLLM",
    ])
    expect(sourcesForKind(SOURCES, "realtime").map((item) => item.name)).toEqual(["DASHSCOPE"])
    expect(sourcesForKind(SOURCES, "tts").map((item) => item.name)).toEqual(["DASHSCOPE"])
    expect(sourcesForKind(SOURCES, "embedding").map((item) => item.name)).toEqual(["DASHSCOPE"])
    expect(sourcesForKind(SOURCES, "asr").map((item) => item.name)).toEqual([
      "DASHSCOPE",
      "TESTLLM",
    ])
  })

  it("默认来源按类型给出且顺序取自接口数据", () => {
    expect(defaultSourceForKind(SOURCES, "chat")).toBe("DASHSCOPE")
    expect(defaultSourceForKind(SOURCES, "realtime")).toBe("DASHSCOPE")
    expect(defaultSourceForKind(SOURCES, "asr")).toBe("DASHSCOPE")
    expect(defaultSourceForKind(SOURCES, undefined)).toBe("DASHSCOPE")
  })

  it("归一来源：受支持保留，不受支持回退默认", () => {
    expect(normalizeSource(SOURCES, "chat", "TESTLLM")).toBe("TESTLLM")
    expect(normalizeSource(SOURCES, "realtime", "TESTLLM")).toBe("DASHSCOPE")
    expect(normalizeSource(SOURCES, "embedding", "DEEPSEEK")).toBe("DASHSCOPE")
  })

  it("类型标签覆盖三类，缺失或未知按聊天显示", () => {
    expect(modelKindLabel("chat")).toBe("聊天")
    expect(modelKindLabel("tts")).toBe("语音合成")
    expect(modelKindLabel("realtime")).toBe("实时语音")
    expect(modelKindLabel(undefined)).toBe("聊天")
    expect(modelKindLabel("unknown")).toBe("聊天")
  })

  it("类型列紧随模型首列，首列副行也带类型", () => {
    const props = OPS_MODEL_COLUMNS.map((column) => column.prop)
    expect(props.indexOf("model")).toBe(0)
    expect(props.indexOf("model_kind")).toBe(1)
    expect(props).toContain("actions")
  })

  it("厂商管理列覆盖厂商、凭证、密钥、地址、类型与操作", () => {
    expect(OPS_SOURCE_COLUMNS.map((column) => column.prop)).toEqual([
      "name",
      "credential_type",
      "api_key_env",
      "connection",
      "kinds",
      "actions",
    ])
  })
})

describe("[P0] 新建模型抽屉的厂商联动与布局", () => {
  it("新建模型带出模型卡片默认上下文与参数默认值", async () => {
    const wrapper = await openCreateDrawer()

    expect(wrapper.findComponent(ModelParamsPanel).props("parameters")).toEqual({
      parallel_tool_calls: true,
    })
  })

  it("模型类型与厂商并列一行，不再显示密钥环境变量与 API 地址", async () => {
    const wrapper = await openCreateDrawer()

    const kindField = fieldByLabel(wrapper, "模型类型")
    const sourceField = fieldByLabel(wrapper, "厂商")
    expect(selectedValue(kindField)).toBe("chat")
    expect(selectedValue(sourceField)).toBe("DASHSCOPE")
    expect(optionLabels(sourceField)).toEqual(["DASHSCOPE", "DEEPSEEK", "TESTLLM"])
    expect(kindField.element.parentElement).toBe(sourceField.element.parentElement)
    expect(kindField.element.parentElement?.className).toContain("ops-field-grid")
    expect(wrapper.text()).not.toContain("密钥环境变量")
    expect(wrapper.text()).not.toContain("API 地址")
  })

  it("厂商下拉数据来自接口返回", async () => {
    const reversed = [...SOURCES].reverse()
    const wrapper = await openCreateDrawer(reversed)

    expect(optionLabels(fieldByLabel(wrapper, "厂商"))).toEqual([
      "TESTLLM",
      "DEEPSEEK",
      "DASHSCOPE",
    ])
    expect(selectedValue(fieldByLabel(wrapper, "厂商"))).toBe("TESTLLM")
  })

  it("切到实时语音后厂商只剩 DASHSCOPE，切回聊天恢复三家", async () => {
    const wrapper = await openCreateDrawer()
    const kindField = fieldByLabel(wrapper, "模型类型")

    await kindField.find("select").setValue("realtime")
    expect(optionValues(fieldByLabel(wrapper, "厂商"))).toEqual(["DASHSCOPE"])
    expect(selectedValue(fieldByLabel(wrapper, "厂商"))).toBe("DASHSCOPE")

    await kindField.find("select").setValue("chat")
    expect(optionValues(fieldByLabel(wrapper, "厂商"))).toEqual([
      "DASHSCOPE",
      "DEEPSEEK",
      "TESTLLM",
    ])
  })

  it("切换模型类型保留仍受支持的厂商", async () => {
    const wrapper = await openCreateDrawer()
    const kindField = fieldByLabel(wrapper, "模型类型")

    await fieldByLabel(wrapper, "厂商").find("select").setValue("TESTLLM")
    await kindField.find("select").setValue("asr")
    expect(selectedValue(fieldByLabel(wrapper, "厂商"))).toBe("TESTLLM")

    await kindField.find("select").setValue("chat")
    expect(selectedValue(fieldByLabel(wrapper, "厂商"))).toBe("TESTLLM")
  })

  it("参数控件并列一行，能力控件并列一行", async () => {
    const wrapper = mount(ModelEditorDialog, {
      props: {
        modelValue: true,
        config: {
          id: 5,
          provider: "openai",
          source: "DASHSCOPE",
          api_key_env: "DASHSCOPE_API_KEY",
          base_url: "https://dashscope.aliyuncs.com/compatible-mode/v1",
          model_name: "qwen4-max",
          model_kind: "chat",
          parameters: {},
          input_types: null,
          voice: "",
          dimensions: null,
        },
      },
      global: { stubs },
    })
    await flushPromises()

    const labels = wrapper.findAll(".sketch-field__label").map((item) => item.text().trim())
    const paramLabels = ["温度", "top_p", "最大输出 token"]
    for (const label of paramLabels) {
      expect(labels.some((item) => item.startsWith(label))).toBe(true)
    }
    expect(wrapper.findAll("button.param-help").length).toBeGreaterThanOrEqual(3)
    const paramParents = paramLabels.map(
      (label) => fieldByLabel(wrapper, label).element.parentElement,
    )
    expect(new Set(paramParents).size).toBe(1)
    expect(paramParents[0]?.className).toContain("ops-field-grid")
    const switchFields = wrapper.findAll(".param-switch-field")
    const thinkingField = switchFields.find((item) => item.text().startsWith("Thinking"))
    const parallelField = switchFields.find((item) => item.text().startsWith("Parallel Tool Calls"))
    expect(thinkingField?.element.parentElement).toBe(parallelField?.element.parentElement)
    expect(thinkingField?.element.parentElement?.className).toContain("ops-field-grid--switches")
    expect(wrapper.findAll("button.param-reset").length).toBeGreaterThanOrEqual(3)

    const imageField = fieldByLabel(wrapper, "输入能力")
    const probeField = fieldByLabel(wrapper, "探测端点")
    expect(imageField.element.parentElement).toBe(probeField.element.parentElement)
  })

  it("模型名称多行删除键显示通用符号 ✕ 并可读名称为删除", async () => {
    const wrapper = await openCreateDrawer()
    await wrapper
      .findAll("button")
      .find((item) => item.text() === "+ 添加一行")
      ?.trigger("click")

    const rows = wrapper.findAll(".sketch-names__row")
    expect(rows).toHaveLength(2)
    const deleteButtons = rows.map((row) => {
      const buttons = row.findAll("button")
      return buttons[buttons.length - 1]
    })
    deleteButtons.forEach((button) => {
      expect(button?.text()).toBe("✕")
      expect(button?.attributes("aria-label")).toBe("删除")
    })
  })

  it("加载模型调用来源 discover 并从远端模型列表回填", async () => {
    api.discoverModelNames.mockResolvedValue({
      data: {
        status: true,
        data: { models: ["custom-a", "custom-b"], source: "remote", reason: "" },
      },
    })
    const wrapper = await openCreateDrawer()
    await fieldByLabel(wrapper, "厂商").find("select").setValue("TESTLLM")
    await flushPromises()

    const loadButton = wrapper.findAll("button").find((item) => item.text() === "加载模型")
    await loadButton?.trigger("click")
    await flushPromises()

    expect(api.discoverModelNames).toHaveBeenCalledWith({ source: "TESTLLM" })
    const names = fieldByLabel(wrapper, "模型名称")
      .findAll("input")
      .map((item) => (item.element as HTMLInputElement).value)
    expect(names).toEqual(["custom-a", "custom-b"])
  })
})

describe("[P0] 实时语音 / 语音合成的单模型与音色位置", () => {
  it("两类语音只有一个名称输入，且没有添加 / 删除", async () => {
    const wrapper = await openCreateDrawer()
    const kindField = fieldByLabel(wrapper, "模型类型")

    for (const kind of ["realtime", "tts"]) {
      await kindField.find("select").setValue(kind)
      const nameField = fieldByLabel(wrapper, "模型名称")
      expect(nameField.findAll("input")).toHaveLength(1)
      expect(nameField.text()).not.toContain("+ 添加一行")
      expect(nameField.text()).not.toContain("删除")
    }
  })

  it("聊天多行切到实时语音只留第一行，切回聊天可继续添加", async () => {
    const wrapper = await openCreateDrawer()
    const addButton = () => wrapper.findAll("button").find((item) => item.text() === "+ 添加一行")

    await addButton()?.trigger("click")
    await addButton()?.trigger("click")
    const inputs = fieldByLabel(wrapper, "模型名称").findAll("input")
    expect(inputs).toHaveLength(3)
    await inputs[0].setValue("model-a")
    await inputs[1].setValue("model-b")
    await inputs[2].setValue("model-c")

    await fieldByLabel(wrapper, "模型类型").find("select").setValue("realtime")
    const single = fieldByLabel(wrapper, "模型名称").findAll("input")
    expect(single).toHaveLength(1)
    expect((single[0].element as HTMLInputElement).value).toBe("model-a")

    await fieldByLabel(wrapper, "模型类型").find("select").setValue("chat")
    expect(fieldByLabel(wrapper, "模型名称").findAll("input")).toHaveLength(1)
    expect(addButton()).toBeTruthy()
  })

  it("模型表单字段按名称、类型、厂商、模型类、上下文与输入能力排列", async () => {
    const wrapper = await openCreateDrawer()
    await fieldByLabel(wrapper, "模型类型").find("select").setValue("tts")

    const labels = wrapper
      .findAll(".sketch-field__label")
      .map((item) => item.text().replace(/\s+/g, ""))
    const ordered = ["模型类型", "厂商", "模型名称", "模型类", "上下文窗口", "输入能力", "音色"]
    const indexes = ordered.map((label) =>
      labels.findIndex((item) => item === label || item.startsWith(`${label}?`)),
    )
    indexes.forEach((index, position) => {
      expect(index).toBeGreaterThanOrEqual(0)
      if (position > 0) expect(index).toBeGreaterThan(indexes[position - 1] ?? 0)
    })
  })

  it("语音合成按来源提交，不提交手工连接字段", async () => {
    api.createModelConfig.mockResolvedValue({ data: { status: true, data: {} } })
    const wrapper = await openCreateDrawer()

    await fieldByLabel(wrapper, "模型类型").find("select").setValue("tts")
    await fieldByLabel(wrapper, "厂商").find("select").setValue("DASHSCOPE")
    await fieldByLabel(wrapper, "模型名称").find("input").setValue("qwen3-tts-flash")
    await fieldByLabel(wrapper, "音色").find("select").setValue("Cherry")

    const saveButton = wrapper.findAll("button").find((item) => item.text() === "保存")
    await saveButton?.trigger("click")
    await flushPromises()

    expect(api.createModelConfig).toHaveBeenCalledTimes(1)
    const payload = api.createModelConfig.mock.calls[0][0]
    expect(payload.model_kind).toBe("tts")
    expect(payload.source).toBe("DASHSCOPE")
    expect(payload.model_name).toBe("qwen3-tts-flash")
    expect(payload.voice).toBe("Cherry")
    expect(payload).not.toHaveProperty("provider")
    expect(payload).not.toHaveProperty("api_key_env")
    expect(payload).not.toHaveProperty("base_url")
  })

  it("聊天按来源提交，请求只带 source", async () => {
    api.createModelConfig.mockResolvedValue({ data: { status: true, data: {} } })
    const wrapper = await openCreateDrawer()

    await fieldByLabel(wrapper, "厂商").find("select").setValue("DEEPSEEK")
    await fieldByLabel(wrapper, "模型名称").find("input").setValue("deepseek-flash")
    const saveButton = wrapper.findAll("button").find((item) => item.text() === "保存")
    await saveButton?.trigger("click")
    await flushPromises()

    const payload = api.createModelConfig.mock.calls[0][0]
    expect(payload.source).toBe("DEEPSEEK")
    expect(payload).not.toHaveProperty("provider")
    expect(payload).not.toHaveProperty("base_url")
  })
})

describe("[P0] 厂商来源管理", () => {
  it("运营可打开来源管理并看到数据库中的来源", async () => {
    const wrapper = mount(ModelConfigs, { global: { stubs } })
    await flushPromises()
    expect(wrapper.text()).toContain("模型管理")
    const sourceTab = wrapper.findAll("button").find((item) => item.text() === "厂商管理")
    expect(sourceTab).toBeTruthy()
    await sourceTab?.trigger("click")
    await flushPromises()

    expect(api.listModelSources).toHaveBeenCalled()
    expect(wrapper.text()).toContain("新增厂商")

    const createButton = wrapper.findAll("button").find((item) => item.text() === "新增厂商")
    await createButton?.trigger("click")
    await flushPromises()
    expect(api.listCredentialOptions).toHaveBeenCalled()
  })
})
