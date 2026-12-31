import { beforeEach, describe, expect, it, vi } from "vitest"
import { flushPromises, mount } from "@vue/test-utils"
import { OPS_CREDENTIAL_MODEL_COLUMNS } from "@/modules/ops-console/constants"

const api = vi.hoisted(() => ({
  listModelConfigs: vi.fn(),
  discoverQuickModels: vi.fn(),
  createQuickModelConfig: vi.fn(),
  updateQuickModelConfig: vi.fn(),
  deleteModelConfig: vi.fn(),
  discoverApiModels: vi.fn(),
  createApiCredential: vi.fn(),
  listCredentialModels: vi.fn(),
  updateCredentialModelClassification: vi.fn(),
  deleteCredentialModel: vi.fn(),
}))

const confirmDecision = vi.hoisted(() => vi.fn())

vi.mock("@/modules/ops-console/api", () => api)
vi.mock("@/shared/components/patterns/confirm", () => ({ confirmDecision }))

import ModelConfigs from "@/modules/ops-console/model-configs.vue"

const ElInputStub = {
  props: ["modelValue", "size"],
  emits: ["update:modelValue"],
  template: `<input class="stub-input" :value="modelValue" @input="$emit('update:modelValue', $event.target.value)" />`,
}

const ElSelectStub = {
  props: [
    "modelValue",
    "disabled",
    "clearable",
    "filterable",
    "allowCreate",
    "defaultFirstOption",
    "placeholder",
  ],
  emits: ["update:modelValue", "change"],
  template: `<select class="stub-select" :value="modelValue" :disabled="disabled" @change="$emit('update:modelValue', $event.target.value); $emit('change', $event.target.value)"><slot /></select>`,
}

const ElOptionStub = {
  props: ["value", "label"],
  template: `<option :value="value">{{ label || value }}</option>`,
}

const AppTooltipStub = {
  template: `<span class="stub-tooltip"><slot /></span>`,
}

const ModelCredentialDialogStub = {
  name: "ModelCredentialDialog",
  props: ["modelValue"],
  emits: ["update:modelValue", "saved"],
  template: `<div v-if="modelValue" class="stub-credential-dialog">
    <button class="stub-credential-saved" type="button" @click="$emit('saved')">saved</button>
  </div>`,
}

const AppTableCellsStub = {
  name: "AppTable",
  props: {
    columns: Array,
    dataSource: Array,
    border: Boolean,
    tableLayout: String,
    accent: String,
  },
  template: `<div class="cell-table">
    <div class="cell-table__headers"><span v-for="column in columns" :key="column.prop">{{ column.label }}</span></div>
    <div v-for="record in dataSource" :key="record.row_key" class="cell-table__row">
      <div data-col="model_id"><slot name="cell-model_id" :record="record" /></div>
      <div data-col="display_name"><slot name="cell-display_name" :record="record" /></div>
      <div data-col="model_kind"><slot name="cell-model_kind" :record="record" /></div>
      <div data-col="model_class"><slot name="cell-model_class" :record="record" /></div>
      <div data-col="dimensions"><slot name="cell-dimensions" :record="record" /></div>
      <div data-col="credential_name"><slot name="cell-credential_name" :record="record" /></div>
      <div data-col="api_protocol"><slot name="cell-api_protocol" :record="record" /></div>
      <div data-col="base_url"><slot name="cell-base_url" :record="record" /></div>
      <div data-col="owned_by"><slot name="cell-owned_by" :record="record" /></div>
      <div data-col="fetched_at"><slot name="cell-fetched_at" :record="record" /></div>
      <div data-col="actions"><slot name="cell-actions" :record="record" /></div>
    </div>
  </div>`,
}

const stubs = {
  "el-input": ElInputStub,
  "el-select": ElSelectStub,
  "el-option": ElOptionStub,
  "AppTooltip": AppTooltipStub,
  "ModelCredentialDialog": ModelCredentialDialogStub,
  "WorkbenchHeader": {
    props: ["title"],
    template: `<header class="stub-header">{{ title }}</header>`,
  },
  "AppTable": AppTableCellsStub,
  "EmptyState": true,
  "ErrorState": true,
  "SkeletonCard": true,
}

const MERGED_ROWS = [
  {
    row_key: "1:11",
    id: 11,
    credential_id: 1,
    credential_name: "Govee-LLM",
    api_protocol: "openai_compatible",
    base_url: "https://gateway.example.test/v1",
    api_key_hint: "1234",
    model_id: "deepseek-v4.1-flash",
    display_name: "DeepSeek V4.1 Flash",
    owned_by: "deepseek",
    model_kind: "chat",
    model_class: "openai_chat",
    dimensions: null,
    fetched_at: "2026-12-30T10:30:00Z",
    updated_at: "2026-12-30T10:30:00Z",
  },
  {
    row_key: "2:12",
    id: 12,
    credential_id: 2,
    credential_name: "DashScope",
    api_protocol: "anthropic",
    base_url: "https://dashscope.example.test/v1",
    api_key_hint: "",
    model_id: "text-embedding-v4",
    display_name: "",
    owned_by: "",
    model_kind: "embedding",
    model_class: "openai_embedding",
    dimensions: 1024,
    fetched_at: null,
    updated_at: "2026-12-30T10:31:00Z",
  },
  {
    row_key: "2:13",
    id: 13,
    credential_id: 2,
    credential_name: "DashScope",
    api_protocol: "anthropic",
    base_url: "https://dashscope.example.test/v1",
    api_key_hint: "",
    model_id: "qwen4-max",
    display_name: "Qwen4 Max",
    owned_by: "alibaba",
    model_kind: "chat",
    model_class: "openai_response",
    dimensions: null,
    fetched_at: "2026-12-30T10:32:00Z",
    updated_at: "2026-12-30T10:32:00Z",
  },
]

function setRows(rows: unknown[]) {
  api.listCredentialModels.mockResolvedValue({
    data: { status: true, data: { count: rows.length, rows } },
  })
}

async function mountModelConfigs(rows: unknown[]) {
  setRows(rows)
  const wrapper = mount(ModelConfigs, { global: { stubs } })
  await flushPromises()
  return wrapper
}

function credentialDialog(wrapper: ReturnType<typeof mount>) {
  return wrapper.findComponent({ name: "ModelCredentialDialog" })
}

beforeEach(() => {
  Object.values(api).forEach((fn) => fn.mockReset())
  confirmDecision.mockReset()
  confirmDecision.mockResolvedValue(true)
  setRows([])
})

describe("[P0] 凭证与模型合并列表", () => {
  it("列表读取凭证与模型的合并接口并展开展示两侧字段", async () => {
    const wrapper = await mountModelConfigs(MERGED_ROWS)

    expect(api.listCredentialModels).toHaveBeenCalledTimes(1)
    expect(api.listModelConfigs).not.toHaveBeenCalled()
    expect(OPS_CREDENTIAL_MODEL_COLUMNS.map((column) => column.label)).toEqual([
      "模型",
      "显示名称",
      "模型族",
      "模型实现标识",
      "向量维度",
      "凭证名称",
      "API 协议",
      "API 地址",
      "归属方",
      "拉取时间",
      "操作",
    ])
    const rows = wrapper.findAll(".cell-table__row")
    expect(rows).toHaveLength(3)
    expect(rows[0].text()).toContain("deepseek-v4.1-flash")
    expect(rows[0].text()).toContain("DeepSeek V4.1 Flash")
    expect((rows[0].find('[data-col="model_kind"] select').element as HTMLSelectElement).value).toBe(
      "chat",
    )
    expect((rows[0].find('[data-col="model_class"] select').element as HTMLSelectElement).value).toBe(
      "openai_chat",
    )
    expect(rows[0].text()).toContain("Govee-LLM")
    expect(rows[0].text()).toContain("OpenAI 兼容")
    expect(rows[0].text()).toContain("https://gateway.example.test/v1")
    expect(rows[0].text()).toContain("deepseek")
    expect(rows[1].find('[data-col="display_name"]').text()).toBe("—")
    expect(rows[1].find('[data-col="owned_by"]').text()).toBe("—")
    expect(rows[1].find('[data-col="fetched_at"]').text()).toBe("—")
    expect(rows[1].find('[data-col="api_protocol"]').text()).toBe("Anthropic")
    expect((rows[1].find('[data-col="model_kind"] select').element as HTMLSelectElement).value).toBe(
      "embedding",
    )
    expect((rows[1].find('[data-col="model_class"] select').element as HTMLSelectElement).value).toBe(
      "openai_embedding",
    )
  })

  it("搜索覆盖模型、凭证名称、API 地址与归属方并重新分页", async () => {
    const wrapper = await mountModelConfigs(MERGED_ROWS)
    const search = wrapper.find(".control-search input")

    await search.setValue("govee")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(1)
    expect(wrapper.findAll(".cell-table__row")[0].text()).toContain("deepseek-v4.1-flash")

    await search.setValue("dashscope.example")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(2)

    await search.setValue("alibaba")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(1)
    expect(wrapper.findAll(".cell-table__row")[0].text()).toContain("qwen4-max")

    await search.setValue("gateway.example")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(1)

    await search.setValue("openai_response")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(1)
    expect(wrapper.findAll(".cell-table__row")[0].text()).toContain("qwen4-max")

    await search.setValue("not-exists")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(0)
  })

  it("配置模型弹窗保存成功后重新加载合并列表", async () => {
    const wrapper = await mountModelConfigs(MERGED_ROWS)
    const credentialButton = wrapper.findAll("button").find((item) => item.text() === "配置模型")
    expect(credentialButton?.exists()).toBe(true)

    await credentialButton?.trigger("click")
    await flushPromises()
    expect(credentialDialog(wrapper).props("modelValue")).toBe(true)
    expect(wrapper.find(".stub-quick-dialog").exists()).toBe(false)

    await wrapper.find(".stub-credential-saved").trigger("click")
    await flushPromises()
    expect(api.listCredentialModels).toHaveBeenCalledTimes(2)
  })

  it("可在合并表内通过下拉修改模型族与模型实现标识并即时保存", async () => {
    api.updateCredentialModelClassification.mockImplementation(
      async (
        modelId: number,
        payload: { model_kind: string; model_class: string; dimensions: number | null },
      ) => ({
        data: {
          status: true,
          data: {
            id: modelId,
            credential_id: 1,
            model_id: "deepseek-v4.1-flash",
            model_kind: payload.model_kind,
            model_class: payload.model_class,
            dimensions: payload.dimensions,
            updated_at: "2026-12-30T11:00:00Z",
          },
        },
      }),
    )
    const wrapper = await mountModelConfigs(MERGED_ROWS)
    const firstRow = wrapper.findAll(".cell-table__row")[0]

    await firstRow.find('[data-col="model_kind"] select').setValue("embedding")
    await flushPromises()
    expect(api.updateCredentialModelClassification).toHaveBeenCalledWith(11, {
      model_kind: "embedding",
      model_class: "",
      dimensions: null,
    })
    expect(
      (firstRow.find('[data-col="model_kind"] select').element as HTMLSelectElement).value,
    ).toBe("embedding")
    expect(
      (firstRow.find('[data-col="model_class"] select').element as HTMLSelectElement).value,
    ).toBe("")

    api.updateCredentialModelClassification.mockClear()
    await firstRow.find('[data-col="model_class"] select').setValue("openai_embedding")
    await flushPromises()
    expect(api.updateCredentialModelClassification).toHaveBeenCalledWith(11, {
      model_kind: "embedding",
      model_class: "openai_embedding",
      dimensions: null,
    })
    expect(
      (firstRow.find('[data-col="model_class"] select').element as HTMLSelectElement).value,
    ).toBe("openai_embedding")
  })

  it("删除模型后刷新合并列表，凭证下无模型时由后端一并删除凭证", async () => {
    api.deleteCredentialModel.mockResolvedValue({
      data: {
        status: true,
        data: { deleted_model_id: 11, credential_id: 1, credential_deleted: true },
      },
    })
    const wrapper = await mountModelConfigs(MERGED_ROWS)
    setRows(MERGED_ROWS.slice(1))
    const firstRow = wrapper.findAll(".cell-table__row")[0]
    const deleteButton = firstRow.find('button[aria-label="删除"]')
    expect(deleteButton.exists()).toBe(true)

    await deleteButton.trigger("click")
    await flushPromises()

    expect(confirmDecision).toHaveBeenCalledWith(
      expect.objectContaining({ message: "删除模型「deepseek-v4.1-flash」？" }),
    )
    expect(api.deleteCredentialModel).toHaveBeenCalledWith(11)
    expect(api.listCredentialModels).toHaveBeenCalledTimes(2)
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(2)
    expect(wrapper.text()).not.toContain("deepseek-v4.1-flash")
  })

})
