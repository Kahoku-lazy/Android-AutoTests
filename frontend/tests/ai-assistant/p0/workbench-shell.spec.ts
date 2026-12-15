import { beforeEach, describe, expect, it, vi } from "vitest"
import { flushPromises, mount } from "@vue/test-utils"
import ElementPlus from "element-plus"
import Workbench from "@/modules/ai-assistant/index.vue"

const api = vi.hoisted(() => ({
  listAssistants: vi.fn(),
  publishAssistant: vi.fn(),
  listSopWorkflows: vi.fn(),
  publishWorkflow: vi.fn(),
  avatarUrl: vi.fn(),
}))

const routerState = vi.hoisted(() => ({ query: {} as Record<string, string> }))
const replace = vi.hoisted(() => vi.fn())
const push = vi.hoisted(() => vi.fn())

vi.mock("@/modules/ai-assistant/api/assistants", () => api)
vi.mock("vue-router", () => ({
  useRoute: () => routerState,
  useRouter: () => ({ push, replace }),
}))
vi.mock("@/shared/composables/useAuthUser", () => ({
  useAuthUser: () => ({ isAssistantAuthor: { value: true } }),
}))
vi.mock("@/modules/ai-assistant/components/SessionWorkbench.vue", () => ({
  default: { template: '<div class="session-workbench-stub" />' },
}))

function card() {
  return {
    assistant_id: "a1",
    display_name: "小助手",
    has_avatar: false,
    marker: "teal",
    model_config_id: 1,
    provider: "deepseek",
    api_key_env: "DEEPSEEK_API_KEY",
    model_name: "deepseek-flash",
    base_url: "",
    system_prompt: "提示词",
    agent_kind: "executor" as const,
    tools: [],
    release_state: "published",
  }
}

function mountPage() {
  return mount(Workbench, {
    global: { plugins: [ElementPlus] },
    attachTo: document.body,
  })
}

describe("平台助手工作台", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    document.body.innerHTML = ""
    routerState.query = {}
    api.listAssistants.mockResolvedValue([card()])
    api.listSopWorkflows.mockResolvedValue([])
    api.publishAssistant.mockResolvedValue({ version: 2 })
    api.publishWorkflow.mockResolvedValue({ version: 2 })
  })

  it("默认进入聊天模式并渲染会话台", async () => {
    const wrapper = mountPage()
    await flushPromises()

    expect(wrapper.find(".session-workbench-stub").exists()).toBe(true)
    expect(wrapper.find(".ai-assistant-page__grid").exists()).toBe(false)
    expect(wrapper.find(".sop-section").exists()).toBe(false)
    expect(wrapper.find(".wb-header .header-actions").exists()).toBe(false)
    wrapper.unmount()
  })

  it("配置模式展示配置动作与工作流", async () => {
    routerState.query = { mode: "config" }
    const wrapper = mountPage()
    await flushPromises()

    expect(wrapper.text()).toContain("管理助手与工作流")
    expect(wrapper.find(".assistant-card__action--config").exists()).toBe(true)
    expect(wrapper.find(".sop-section").exists()).toBe(true)
    wrapper.unmount()
  })

  it("切换模式写回查询参数", async () => {
    const wrapper = mountPage()
    await flushPromises()

    const configButton = wrapper
      .findAll(".ai-shell__modes button")
      .find((button) => button.text() === "配置模式")
    expect(configButton).toBeTruthy()
    await configButton?.trigger("click")

    expect(replace).toHaveBeenCalledWith({ query: { mode: "config" } })
    wrapper.unmount()
  })

  it("配置与新建入口进入独立配置页而不是弹窗", async () => {
    routerState.query = { mode: "config" }
    const wrapper = mountPage()
    await flushPromises()

    await wrapper.find(".assistant-card__action--config").trigger("click")
    expect(push).toHaveBeenCalledWith("/ai-assistant/assistants/a1")
    expect(wrapper.find(".el-dialog").exists()).toBe(false)

    const createButton = wrapper
      .findAll("button")
      .find((button) => button.text() === "新建助手")
    expect(createButton).toBeTruthy()
    await createButton?.trigger("click")
    expect(push).toHaveBeenCalledWith("/ai-assistant/assistants/new")
    wrapper.unmount()
  })
})
