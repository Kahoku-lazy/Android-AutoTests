import { defineComponent } from "vue"
import { flushPromises, mount } from "@vue/test-utils"
import { beforeEach, describe, expect, it, vi } from "vitest"
import AssistantConfigPage from "@/modules/ai-assistant/AssistantConfigPage.vue"
import WorkbenchCrumbs from "@/shared/components/WorkbenchCrumbs.vue"
import type { AssistantCard, SopWorkflow } from "@/modules/ai-assistant/types"

const routerState = vi.hoisted(() => ({
  name: "ai-assistant-config",
  params: {} as Record<string, string>,
  push: vi.fn(),
  guards: [] as Array<() => unknown>,
}))

vi.mock("vue-router", () => ({
  useRoute: () => ({ name: routerState.name, params: routerState.params }),
  useRouter: () => ({ push: routerState.push }),
  onBeforeRouteLeave: (guard: () => unknown) => {
    routerState.guards.push(guard)
  },
}))

const authState = vi.hoisted(() => ({ author: true }))
vi.mock("@/shared/composables/useAuthUser", () => ({
  useAuthUser: () => ({ isOperator: { value: authState.author } }),
}))

const api = vi.hoisted(() => ({
  listAssistants: vi.fn(),
  listSopWorkflows: vi.fn(),
}))
vi.mock("@/modules/ai-assistant/api/assistants", () => ({
  ...api,
  listModelOptions: vi.fn(async () => []),
  listToolCatalog: vi.fn(async () => []),
  listSkillCatalog: vi.fn(async () => []),
  createAssistant: vi.fn(),
  updateAssistant: vi.fn(),
  deleteAssistant: vi.fn(),
  avatarUrl: vi.fn(async () => ""),
}))

vi.mock("element-plus", () => ({
  ElMessage: { error: vi.fn(), success: vi.fn(), warning: vi.fn() },
}))

vi.mock("@/shared/components/patterns/confirm", () => ({
  confirmDecision: vi.fn(async () => true),
}))

import { confirmDecision } from "@/shared/components/patterns/confirm"

const formState = vi.hoisted(() => ({ dirty: false }))

const FormStub = defineComponent({
  name: "AssistantForm",
  props: {
    card: { type: Object as () => AssistantCard | null, default: null },
    workflows: { type: Array as () => SopWorkflow[], default: () => [] },
  },
  emits: ["saved", "deleted"],
  setup(props, { emit, expose }) {
    expose({
      save: async () => {
        emit("saved")
      },
      remove: async () => {
        emit("deleted")
      },
      saving: false,
      deleting: false,
      dirty: formState.dirty,
      form: {
        displayName: props.card?.display_name || "未命名助手",
        agentKind: props.card?.agent_kind || "executor",
      },
      avatarPreview: "",
      previewModelLabel: props.card?.model_name || "未选择模型",
    })
    return {}
  },
  template: `<div class="assistant-form-stub" />`,
})

const card: AssistantCard = {
  assistant_id: "a1",
  display_name: "小助手",
  has_avatar: false,
  marker: "teal",
  provider: "deepseek",
  api_key_env: "DEEPSEEK_API_KEY",
  model_name: "deepseek-flash",
  base_url: "",
  system_prompt: "提示词",
  agent_kind: "executor",
  tools: [],
  skills: [],
  release_state: "draft",
}

function mountPage() {
  return mount(AssistantConfigPage, {
    global: {
      stubs: {
        WorkbenchHeader: true,
        AssistantForm: FormStub,
      },
    },
  })
}

function buttonWithText(wrapper: ReturnType<typeof mount>, text: string) {
  const button = wrapper.findAll("button").find((node) => node.text() === text)
  if (!button) throw new Error(`找不到按钮：${text}`)
  return button
}

describe("助手配置页", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    routerState.name = "ai-assistant-config"
    routerState.params = { assistantId: "a1" }
    routerState.guards.length = 0
    routerState.push.mockResolvedValue(undefined)
    authState.author = true
    formState.dirty = false
    api.listAssistants.mockResolvedValue([card])
    api.listSopWorkflows.mockResolvedValue([])
    vi.mocked(confirmDecision).mockResolvedValue(true)
  })

  it("编辑页加载表单、分区目录与返回配置，不再显示名片预览", async () => {
    const wrapper = mountPage()
    await flushPromises()
    expect(wrapper.find(".assistant-form-stub").exists()).toBe(true)
    expect(wrapper.find(".assistant-config__card").exists()).toBe(false)
    expect(wrapper.findAll(".assistant-config__anchor").map((item) => item.text())).toEqual([
      "助手信息",
      "模型与参数",
      "系统提示词",
      "工具与技能",
    ])

    const crumbs = wrapper.findComponent(WorkbenchCrumbs)
    expect(crumbs.props("backTo")).toBe("/ai-assistant?mode=config")
    expect(crumbs.props("items")).toHaveLength(3)
    expect(crumbs.props("items")[2]).toEqual({ label: "小助手" })
    expect(api.listAssistants).toHaveBeenCalledTimes(1)
  })

  it("底部操作栏位于滚动内容区之外，固定在页面底栏", async () => {
    const wrapper = mountPage()
    await flushPromises()
    const actions = wrapper.find(".assistant-config__actions")
    expect(actions.exists()).toBe(true)
    expect(actions.element.parentElement?.classList.contains("doc-page")).toBe(true)
    expect(wrapper.find(".doc-body .assistant-config__actions").exists()).toBe(false)
  })

  it("找不到助手时显示空态并可回配置模式", async () => {
    routerState.params = { assistantId: "missing" }
    const wrapper = mountPage()
    await flushPromises()
    expect(wrapper.text()).toContain("找不到这位助手")
    await buttonWithText(wrapper, "回配置模式").trigger("click")
    expect(routerState.push).toHaveBeenCalledWith({
      path: "/ai-assistant",
      query: { mode: "config" },
    })
  })

  it("加载失败显示错误态并支持重试", async () => {
    api.listAssistants.mockRejectedValueOnce({ message: "网络错误" })
    const wrapper = mountPage()
    await flushPromises()
    expect(wrapper.text()).toContain("网络连接失败，请稍后重试")
    await buttonWithText(wrapper, "重试").trigger("click")
    await flushPromises()
    expect(api.listAssistants).toHaveBeenCalledTimes(2)
    expect(wrapper.find(".assistant-form-stub").exists()).toBe(true)
  })

  it("新建路由渲染空表单且不显示删除", async () => {
    routerState.name = "ai-assistant-create"
    routerState.params = {}
    const wrapper = mountPage()
    await flushPromises()
    expect(wrapper.find(".assistant-form-stub").exists()).toBe(true)
    expect(api.listAssistants).not.toHaveBeenCalled()
    expect(wrapper.findAll("button").some((node) => node.text() === "删除助手")).toBe(false)
    expect(wrapper.findComponent(WorkbenchCrumbs).props("items")[2]).toEqual({ label: "新建助手" })
    expect(buttonWithText(wrapper, "保存").exists()).toBe(true)
  })

  it("未保存离开先确认，取消确认会拦住", async () => {
    formState.dirty = true
    vi.mocked(confirmDecision).mockResolvedValueOnce(false)
    mountPage()
    await flushPromises()
    expect(routerState.guards).toHaveLength(1)
    const allowed = await routerState.guards[0]()
    expect(confirmDecision).toHaveBeenCalled()
    expect(allowed).toBe(false)
  })

  it("未保存离开确认后放行", async () => {
    formState.dirty = true
    vi.mocked(confirmDecision).mockResolvedValueOnce(true)
    mountPage()
    await flushPromises()
    const allowed = await routerState.guards[0]()
    expect(allowed).toBe(true)
  })

  it("保存成功返回配置模式列表", async () => {
    const wrapper = mountPage()
    await flushPromises()
    await buttonWithText(wrapper, "保存").trigger("click")
    await flushPromises()
    expect(routerState.push).toHaveBeenCalledWith({
      path: "/ai-assistant",
      query: { mode: "config" },
    })
  })

  it("非作者不显示保存与删除动作", async () => {
    authState.author = false
    const wrapper = mountPage()
    await flushPromises()
    expect(wrapper.findAll("button").some((node) => node.text() === "保存")).toBe(false)
    expect(wrapper.findAll("button").some((node) => node.text() === "删除助手")).toBe(false)
    expect(wrapper.findAll("button").some((node) => node.text() === "取消")).toBe(true)
  })
})
