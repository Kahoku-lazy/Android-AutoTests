import { beforeEach, describe, expect, it, vi } from "vitest"
import { flushPromises, mount } from "@vue/test-utils"
import {
  modelInputFormatsLabel,
  modelKindLabel,
  modelKindTone,
  OPS_MODEL_COLUMNS,
  OPS_MODEL_KIND_TABS,
} from "@/modules/ops-console/constants"

const api = vi.hoisted(() => ({
  listModelConfigs: vi.fn(),
  discoverQuickModels: vi.fn(),
  createQuickModelConfig: vi.fn(),
  updateQuickModelConfig: vi.fn(),
  deleteModelConfig: vi.fn(),
}))

vi.mock("@/modules/ops-console/api", () => api)

import ModelConfigs from "@/modules/ops-console/model-configs.vue"

const ElInputStub = {
  props: ["modelValue", "size"],
  emits: ["update:modelValue"],
  template: `<input class="stub-input" :value="modelValue" @input="$emit('update:modelValue', $event.target.value)" />`,
}

const AppTooltipStub = {
  template: `<span class="stub-tooltip"><slot /></span>`,
}

const ModelQuickCreateDialogStub = {
  name: "ModelQuickCreateDialog",
  props: ["modelValue", "config"],
  emits: ["update:modelValue", "saved"],
  template: `<div v-if="modelValue" class="stub-quick-dialog" />`,
}

const AppTableCellsStub = {
  name: "AppTable",
  props: {
    columns: Array,
    dataSource: Array,
    border: Boolean,
    tableLayout: String,
    allowDragLastColumn: Boolean,
    rowStyle: Function,
  },
  template: `<div class="cell-table">
    <div class="cell-table__headers"><span v-for="column in columns" :key="column.prop">{{ column.label }}</span></div>
    <div v-for="record in dataSource" :key="record.id" class="cell-table__row">
      <div data-col="model"><slot name="cell-model" :record="record" /></div>
      <div data-col="provider"><slot name="cell-provider" :record="record" /></div>
      <div data-col="model_kind"><slot name="cell-model_kind" :record="record" /></div>
      <div data-col="input_types"><slot name="cell-input_types" :record="record" /></div>
      <div data-col="updated_at"><slot name="cell-updated_at" :record="record" /></div>
      <div data-col="actions"><slot name="cell-actions" :record="record" /></div>
    </div>
  </div>`,
}

const stubs = {
  "el-input": ElInputStub,
  "AppTooltip": AppTooltipStub,
  "ModelQuickCreateDialog": ModelQuickCreateDialogStub,
  "WorkbenchHeader": {
    props: ["title"],
    template: `<header class="stub-header">{{ title }}</header>`,
  },
  "AppTable": AppTableCellsStub,
  "EmptyState": true,
  "ErrorState": true,
  "SkeletonCard": true,
}

const CHAT_ROW = {
  id: 11,
  provider: "公司网关",
  source: "TESTLLM",
  model_class: "openai_chat",
  model_kind: "chat",
  input_types: ["text/plain", "image/png", "image/jpeg"],
  api_key_env: "SECRET_KEY_ENV",
  base_url: "https://hidden-address.example.test/v1",
  model_name: "deepseek-v4.1-flash",
  updated_at: "2026-12-22T03:47:36.485735Z",
}

const EMBEDDING_ROW = {
  id: 12,
  provider: "",
  source: "",
  model_name: "text-embedding-v4",
  model_kind: "embedding",
  input_types: null,
  dimensions: 1024,
  api_key_env: "OTHER_HIDDEN_KEY",
  base_url: "https://other-hidden.example.test/v1",
}

const LEGACY_ROWS = [
  {
    id: 13,
    provider: "dashscope",
    model_name: "qwen3-tts-flash",
    model_kind: "tts",
    input_types: ["text/plain"],
    api_key_env: "TTS_HIDDEN_KEY",
    base_url: "https://tts-hidden.example.test/v1",
  },
  {
    id: 14,
    provider: "dashscope",
    model_name: "qwen3-asr-flash",
    model_kind: "asr",
    input_types: ["text/plain"],
    api_key_env: "ASR_HIDDEN_KEY",
    base_url: "https://asr-hidden.example.test/v1",
  },
  {
    id: 15,
    provider: "dashscope",
    model_name: "qwen-omni-realtime",
    model_kind: "realtime",
    input_types: ["text/plain"],
    api_key_env: "REALTIME_HIDDEN_KEY",
    base_url: "https://realtime-hidden.example.test/v1",
  },
  {
    id: 16,
    provider: "unknown-gateway",
    model_name: "unknown-legacy-model",
    model_kind: undefined,
    input_types: ["text/plain"],
    api_key_env: "UNKNOWN_HIDDEN_KEY",
    base_url: "https://unknown-hidden.example.test/v1",
  },
]

function setConfigs(rows: unknown[]) {
  api.listModelConfigs.mockResolvedValue({ data: { status: true, data: { configs: rows } } })
}

async function mountModelConfigs(rows: unknown[]) {
  setConfigs(rows)
  const wrapper = mount(ModelConfigs, { global: { stubs } })
  await flushPromises()
  return wrapper
}

function quickDialog(wrapper: ReturnType<typeof mount>) {
  return wrapper.findComponent({ name: "ModelQuickCreateDialog" })
}

beforeEach(() => {
  Object.values(api).forEach((fn) => fn.mockReset())
  setConfigs([])
})

describe("[P0] 模型类型与列表常量", () => {
  it("类型筛选只保留全部、聊天与向量", () => {
    expect(OPS_MODEL_KIND_TABS).toEqual([
      { key: "all", label: "全部" },
      { key: "chat", label: "聊天" },
      { key: "embedding", label: "向量" },
    ])
  })

  it("类型标签与色块只覆盖聊天与向量，未知旧值不回落聊天", () => {
    expect(modelKindLabel("chat")).toBe("聊天")
    expect(modelKindLabel("embedding")).toBe("向量")
    for (const legacy of ["tts", "asr", "realtime", "", undefined, "unknown"]) {
      expect(modelKindLabel(legacy)).toBe("—")
      expect(modelKindLabel(legacy)).not.toBe("聊天")
    }
    expect(modelKindTone("chat")).toBe("neutral")
    expect(modelKindTone("embedding")).toBe("info")
    expect(modelKindTone("tts")).toBe("neutral")
    expect(modelKindTone("unknown")).toBe("neutral")
  })

  it("模型管理列按模型、厂商、类型、输入格式、最新修改时间与操作排列", () => {
    const props = OPS_MODEL_COLUMNS.map((column) => column.prop)
    expect(props).toEqual([
      "model",
      "provider",
      "model_kind",
      "input_types",
      "updated_at",
      "actions",
    ])
    expect(OPS_MODEL_COLUMNS.map((column) => column.label)).toEqual([
      "模型",
      "厂商",
      "类型",
      "输入格式",
      "最新修改时间",
      "操作",
    ])
    expect(OPS_MODEL_COLUMNS[0]).toMatchObject({ align: "left", headerAlign: "left" })
  })

  it("只有类型列居中，其余列左对齐；文本列不截断，列宽全部走最小宽度", () => {
    const columns = Object.fromEntries(OPS_MODEL_COLUMNS.map((column) => [column.prop, column]))
    expect(columns.model_kind).toMatchObject({ align: "center", headerAlign: "center" })
    for (const prop of ["model", "provider", "input_types", "updated_at", "actions"]) {
      expect(columns[prop]).toMatchObject({ align: "left", headerAlign: "left" })
    }
    for (const prop of [
      "model",
      "provider",
      "model_kind",
      "input_types",
      "updated_at",
      "actions",
    ]) {
      expect(columns[prop].showOverflowTooltip).toBe(false)
    }
    for (const column of OPS_MODEL_COLUMNS) {
      expect("width" in column).toBe(false)
      expect(column.minWidth).toBeGreaterThan(0)
    }
  })

  it("输入格式将文本与图片映射为可读标签并保留未知 MIME", () => {
    expect(modelInputFormatsLabel(["text/plain", "image/png", "image/jpeg"])).toBe("文本、图片")
    expect(modelInputFormatsLabel(["image/png"])).toBe("图片")
    expect(modelInputFormatsLabel(["text/plain"])).toBe("文本")
    expect(modelInputFormatsLabel(["text/plain", "application/pdf"])).toBe("文本、application/pdf")
    expect(modelInputFormatsLabel(null)).toBe("—")
    expect(modelInputFormatsLabel([])).toBe("—")
  })
})

describe("[P0] 模型管理列表", () => {
  it("列表页带极光描线主题钩子，筛选、搜索与新建键保持可用", async () => {
    const wrapper = await mountModelConfigs([CHAT_ROW, EMBEDDING_ROW])

    expect(wrapper.classes()).toContain("model-config-page")
    expect(wrapper.find(".ops-controls .filter-tabs--solid").exists()).toBe(true)
    expect(wrapper.find(".ops-controls .control-search").exists()).toBe(true)
    expect(wrapper.find(".ops-controls .control-key.model-create-key").exists()).toBe(true)
  })

  it("页面只有模型管理，不提供厂商管理入口", async () => {
    const wrapper = await mountModelConfigs([CHAT_ROW, EMBEDDING_ROW])
    expect(wrapper.text()).toContain("模型配置")
    expect(wrapper.text()).not.toContain("厂商管理")
    expect(wrapper.text()).not.toContain("新增厂商")
    expect(wrapper.text()).not.toContain("高级编辑")
    expect(wrapper.findAll("button").some((item) => item.text() === "厂商管理")).toBe(false)
    expect(wrapper.find(".stub-quick-dialog").exists()).toBe(false)
  })

  it("类型筛选只显示全部、聊天、向量，历史其他类型不进入列表", async () => {
    const wrapper = await mountModelConfigs([CHAT_ROW, EMBEDDING_ROW, ...LEGACY_ROWS])

    expect(wrapper.findAll(".filter-tab").map((item) => item.text())).toEqual([
      "全部",
      "聊天",
      "向量",
    ])
    const rows = wrapper.findAll(".cell-table__row")
    expect(rows).toHaveLength(2)
    expect(wrapper.text()).toContain("deepseek-v4.1-flash")
    expect(wrapper.text()).toContain("text-embedding-v4")
    expect(wrapper.text()).not.toContain("qwen3-tts-flash")
    expect(wrapper.text()).not.toContain("qwen3-asr-flash")
    expect(wrapper.text()).not.toContain("qwen-omni-realtime")
    expect(wrapper.text()).not.toContain("unknown-legacy-model")
    expect(wrapper.text()).not.toContain("语音合成")
  })

  it("切到向量后只看向量且不重新请求接口", async () => {
    const wrapper = await mountModelConfigs([CHAT_ROW, EMBEDDING_ROW, ...LEGACY_ROWS])
    expect(api.listModelConfigs).toHaveBeenCalledTimes(1)

    await wrapper.find('.filter-tab[data-key="embedding"]').trigger("click")
    await flushPromises()

    expect(wrapper.findAll(".cell-table__row")).toHaveLength(1)
    expect(wrapper.text()).toContain("text-embedding-v4")
    expect(wrapper.text()).not.toContain("deepseek-v4.1-flash")
    expect(wrapper.find(".control-pager__info").text()).toContain("共 1 条")
    expect(api.listModelConfigs).toHaveBeenCalledTimes(1)
  })

  it("类型筛选与关键字叠加，清空关键字母筛选保持不变", async () => {
    const wrapper = await mountModelConfigs([CHAT_ROW, EMBEDDING_ROW, ...LEGACY_ROWS])

    await wrapper.find('.filter-tab[data-key="chat"]').trigger("click")
    await flushPromises()
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(1)
    expect(wrapper.text()).toContain("deepseek-v4.1-flash")

    const search = wrapper.find("input.stub-input")
    await search.setValue("公司网关")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(1)
    expect(wrapper.find(".control-pager__info").text()).toContain("共 1 条")

    await search.setValue("向量")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(0)

    await search.setValue("")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(1)
    expect(wrapper.find('.filter-tab[data-key="chat"]').classes()).toContain("active")
  })

  it("切换类型筛选回到第 1 页", async () => {
    const manyRows = Array.from({ length: 12 }, (_, index) => ({
      ...CHAT_ROW,
      id: 100 + index,
      model_name: `chat-model-${index + 1}`,
    }))
    const wrapper = await mountModelConfigs([...manyRows, EMBEDDING_ROW])
    expect(wrapper.find(".control-pager__info").text()).toContain("第 1 / 2 页")

    await wrapper.find('button[aria-label="下一页"]').trigger("click")
    await flushPromises()
    expect(wrapper.find(".control-pager__info").text()).toContain("第 2 / 2 页")

    await wrapper.find('.filter-tab[data-key="embedding"]').trigger("click")
    await flushPromises()
    expect(wrapper.find(".control-pager__info").text()).toContain("第 1 / 1 页")
    expect(wrapper.find(".control-pager__info").text()).toContain("共 1 条")
  })

  it("首列只显示模型名，厂商显示自定义名称，输入格式与修改时间按值展示", async () => {
    const wrapper = await mountModelConfigs([CHAT_ROW, EMBEDDING_ROW])

    expect(wrapper.findAll(".cell-table__headers span").map((item) => item.text())).toEqual([
      "模型",
      "厂商",
      "类型",
      "输入格式",
      "最新修改时间",
      "操作",
    ])
    const rendered = wrapper.findAll(".cell-table__row")
    expect(rendered).toHaveLength(2)
    const first = rendered[0]
    const modelCell = first.find('[data-col="model"]')
    expect(modelCell.text()).toBe("deepseek-v4.1-flash")
    expect(modelCell.find(".ops-avatar").exists()).toBe(false)
    expect(modelCell.find("svg").exists()).toBe(false)
    expect(first.find('[data-col="provider"]').text()).toBe("公司网关")
    expect(first.find('[data-col="provider"]').text()).not.toContain("TESTLLM")
    expect(first.find('[data-col="model_kind"]').text()).toBe("聊天")
    expect(first.find('[data-col="input_types"]').text()).toBe("文本、图片")
    const time = first.find('[data-col="updated_at"] time')
    expect(time.attributes("datetime")).toBe("2026-12-22T03:47:36.485735Z")
    expect(time.text()).toMatch(/^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$/)

    const second = rendered[1]
    expect(second.find('[data-col="provider"]').text()).toBe("—")
    expect(second.find('[data-col="model_kind"]').text()).toBe("向量")
    expect(second.find('[data-col="input_types"]').text()).toBe("—")
    expect(second.find('[data-col="updated_at"]').text()).toBe("—")
  })

  it("搜索按模型名、厂商名称、类型和输入格式过滤，不命中隐藏的密钥或地址", async () => {
    const wrapper = await mountModelConfigs([CHAT_ROW, EMBEDDING_ROW, ...LEGACY_ROWS])
    const search = wrapper.find("input.stub-input")

    await search.setValue("公司网关")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(1)
    expect(wrapper.text()).toContain("deepseek-v4.1-flash")

    await search.setValue("向量")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(1)
    expect(wrapper.text()).toContain("text-embedding-v4")

    await search.setValue("图片")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(1)
    expect(wrapper.text()).toContain("deepseek-v4.1-flash")

    await search.setValue("SECRET_KEY_ENV")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(0)

    await search.setValue("hidden-address")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(0)

    await search.setValue("qwen3-tts-flash")
    expect(wrapper.findAll(".cell-table__row")).toHaveLength(0)
  })

  it("新建模型打开唯一的快速弹窗", async () => {
    const wrapper = await mountModelConfigs([CHAT_ROW, EMBEDDING_ROW])
    const createButton = wrapper.findAll("button").find((item) => item.text() === "新建模型")
    await createButton?.trigger("click")
    await flushPromises()

    expect(quickDialog(wrapper).props("modelValue")).toBe(true)
    expect(quickDialog(wrapper).props("config")).toBeNull()
    expect(wrapper.findAll(".stub-quick-dialog")).toHaveLength(1)
  })

  it("聊天与向量行的编辑都打开同一个快速弹窗", async () => {
    const wrapper = await mountModelConfigs([CHAT_ROW, EMBEDDING_ROW, ...LEGACY_ROWS])

    const editButtons = wrapper.findAll('button[aria-label="编辑"]')
    expect(editButtons).toHaveLength(2)

    await editButtons[0].trigger("click")
    await flushPromises()
    expect(quickDialog(wrapper).props("modelValue")).toBe(true)
    expect(quickDialog(wrapper).props("config")).toEqual(CHAT_ROW)

    await editButtons[1].trigger("click")
    await flushPromises()
    expect(quickDialog(wrapper).props("modelValue")).toBe(true)
    expect(quickDialog(wrapper).props("config")).toEqual(EMBEDDING_ROW)
    expect(wrapper.findAll(".stub-quick-dialog")).toHaveLength(1)
  })

  it("模型表格开启列边界与自适应布局，支持拖拽列宽并暴露行高调整入口", async () => {
    const wrapper = await mountModelConfigs([CHAT_ROW])
    const table = wrapper.findComponent({ name: "AppTable" })

    expect(table.props("border")).toBe(true)
    expect(table.props("tableLayout")).toBe("fixed")
    expect(table.props("allowDragLastColumn")).toBe(true)
    expect(typeof table.props("rowStyle")).toBe("function")
    expect(table.props("rowStyle")({ row: CHAT_ROW, rowIndex: 0 })).toEqual({})
    expect(wrapper.find('.model-row-resizer[aria-label^="拖动调整行高"]').exists()).toBe(true)
  })
})
