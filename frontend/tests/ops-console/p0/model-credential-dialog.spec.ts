import { beforeEach, describe, expect, it, vi } from "vitest"
import { flushPromises, mount } from "@vue/test-utils"

const api = vi.hoisted(() => ({
  listModelConfigs: vi.fn(),
  discoverQuickModels: vi.fn(),
  createQuickModelConfig: vi.fn(),
  updateQuickModelConfig: vi.fn(),
  deleteModelConfig: vi.fn(),
  discoverApiModels: vi.fn(),
  createApiCredential: vi.fn(),
  updateCredentialModelClassification: vi.fn(),
  deleteCredentialModel: vi.fn(),
}))

vi.mock("@/modules/ops-console/api", () => api)

import ModelCredentialDialog from "@/modules/ops-console/components/ModelCredentialDialog.vue"

const FormDialogStub = {
  name: "FormDialog",
  props: ["modelValue", "title", "submitText", "submitting", "submitDisabled"],
  emits: ["update:modelValue", "submit"],
  template: `<div v-if="modelValue" class="stub-form-dialog">
    <h2>{{ title }}</h2>
    <slot />
    <button class="stub-save" type="button" :disabled="submitting || submitDisabled" @click="$emit('submit')">{{ submitText }}</button>
  </div>`,
}

const DoodleBtnStub = {
  props: ["disabled", "loading"],
  emits: ["click"],
  template: `<button class="stub-doodle-btn" type="button" :disabled="disabled || loading" @click="$emit('click')"><slot /></button>`,
}

const ElInputStub = {
  props: ["modelValue", "type", "showPassword"],
  emits: ["update:modelValue"],
  template: `<input class="stub-input" :value="modelValue" @input="$emit('update:modelValue', $event.target.value)" />`,
}

const ElSelectStub = {
  props: ["modelValue"],
  emits: ["update:modelValue"],
  template: `<select class="stub-select" :value="modelValue" @change="$emit('update:modelValue', $event.target.value)"><slot /></select>`,
}

const ElOptionStub = {
  props: ["value", "label"],
  template: `<option :value="value">{{ label }}</option>`,
}

const stubs = {
  FormDialog: FormDialogStub,
  DoodleBtn: DoodleBtnStub,
  "el-input": ElInputStub,
  "el-select": ElSelectStub,
  "el-option": ElOptionStub,
}

const MODELS = [
  {
    model_id: "gpt-4o",
    display_name: "GPT-4o",
    owned_by: "openai",
    model_kind: "",
    model_class: "",
    metadata: { object: "model" },
  },
  {
    model_id: "text-embedding-3-large",
    display_name: "",
    owned_by: "openai",
    model_kind: "",
    model_class: "",
    metadata: {},
  },
]

function field(wrapper: ReturnType<typeof mount>, label: string) {
  const found = wrapper
    .findAll(".sketch-field")
    .find((item) => item.find(".sketch-field__label").text().startsWith(label))
  if (!found) throw new Error(`找不到字段：${label}`)
  return found
}

async function fillCredential(wrapper: ReturnType<typeof mount>) {
  await field(wrapper, "配置名称").find("input").setValue("公司模型网关")
  await field(wrapper, "API 地址").find("input").setValue("https://gateway.example.test/v1")
  await field(wrapper, "API 密钥").find("input").setValue("sk-credential-test-5678")
}

function findButton(wrapper: ReturnType<typeof mount>, text: string) {
  return wrapper.findAll("button").find((item) => item.text() === text)
}

async function mountDialog() {
  const wrapper = mount(ModelCredentialDialog, {
    props: { modelValue: true },
    global: { stubs },
  })
  await flushPromises()
  return wrapper
}

beforeEach(() => {
  Object.values(api).forEach((fn) => fn.mockReset())
  api.discoverApiModels.mockResolvedValue({
    data: { status: true, data: { count: MODELS.length, models: MODELS } },
  })
  api.createApiCredential.mockResolvedValue({
    data: {
      status: true,
      data: {
        credential: {
          id: 3,
          name: "公司模型网关",
          api_protocol: "openai_compatible",
          base_url: "https://gateway.example.test/v1",
          api_key_hint: "5678",
          has_api_key: true,
          last_fetched_at: "2026-12-29T10:30:00Z",
        },
        count: MODELS.length,
        models: MODELS,
      },
    },
  })
})

describe("[P0] API 凭证配置弹窗", () => {
  it("填写凭证后加载模型表格，点击保存才写入两张表", async () => {
    const wrapper = await mountDialog()
    expect(wrapper.find(".stub-form-dialog h2").text()).toBe("配置模型")
    await fillCredential(wrapper)

    expect(api.discoverApiModels).not.toHaveBeenCalled()
    await findButton(wrapper, "加载模型")?.trigger("click")
    await flushPromises()

    expect(api.discoverApiModels).toHaveBeenCalledWith({
      api_protocol: "openai_compatible",
      base_url: "https://gateway.example.test/v1",
      api_key: "sk-credential-test-5678",
    })
    expect(api.createApiCredential).not.toHaveBeenCalled()
    expect(wrapper.text()).toContain("共 2 个可用模型")
    expect(wrapper.findAll("tbody tr")).toHaveLength(2)
    expect(wrapper.text()).toContain("gpt-4o")
    expect(wrapper.text()).toContain("GPT-4o")
    expect(wrapper.text()).toContain("text-embedding-3-large")
    expect(wrapper.find('[data-col="model_kind"]').exists()).toBe(false)
    expect(wrapper.find('[data-col="model_class"]').exists()).toBe(false)

    await wrapper.find(".stub-save").trigger("click")
    await flushPromises()

    expect(api.createApiCredential).toHaveBeenCalledTimes(1)
    expect(api.createApiCredential).toHaveBeenCalledWith({
      name: "公司模型网关",
      api_protocol: "openai_compatible",
      base_url: "https://gateway.example.test/v1",
      api_key: "sk-credential-test-5678",
      models: MODELS,
    })
    expect(wrapper.emitted("saved")).toBeTruthy()
    const emittedVisibility = wrapper.emitted("update:modelValue") || []
    expect(emittedVisibility[emittedVisibility.length - 1]).toEqual([false])
  })

  it("加载后修改连接信息会清空旧表格，未重新加载时不能保存", async () => {
    const wrapper = await mountDialog()
    await fillCredential(wrapper)
    await findButton(wrapper, "加载模型")?.trigger("click")
    await flushPromises()
    expect(wrapper.findAll("tbody tr")).toHaveLength(2)

    await field(wrapper, "API 地址").find("input").setValue("https://other.example.test/v1")
    await flushPromises()

    expect(wrapper.text()).not.toContain("共 2 个可用模型")
    expect(wrapper.findAll("tbody tr")).toHaveLength(0)
    await wrapper.find(".stub-save").trigger("click")
    await flushPromises()
    expect(api.createApiCredential).not.toHaveBeenCalled()
    expect(wrapper.emitted("saved")).toBeFalsy()
  })
})
