import { flushPromises, mount } from "@vue/test-utils"
import { beforeEach, describe, expect, it, vi } from "vitest"
import TaskCreateDialog from "@/modules/task-list/components/TaskCreateDialog.vue"

const runWorkflow = vi.fn(async (_payload?: unknown) => ({ id: 42, status: "pending" }))

const workflows = [
  {
    id: 7,
    name: "UI execute",
    kind: "ui_automation",
    orchestration: "sop",
    release_version: 3,
  },
  {
    id: 8,
    name: "Case authoring",
    kind: "case_authoring",
    orchestration: "sop",
    release_version: 1,
  },
]

vi.mock("vue-router", () => ({
  useRouter: () => ({ push: vi.fn() }),
}))

vi.mock("@/modules/task-list/api/tasks", () => ({
  listWorkflowOptions: vi.fn(async () => workflows),
  listAutomationProjects: vi.fn(async () => [
    {
      id: 3,
      name: "Automation",
      rows: [
        { id: "TC-1", title: "Open home" },
        { id: "TC-2", title: "Open settings" },
      ],
    },
    { id: 4, name: "Auth", rows: [{ id: "TC-9", title: "Disabled account" }] },
  ]),
  runSopWorkflow: (payload: unknown) => runWorkflow(payload),
}))

vi.mock("@/shared/api/devices", () => ({
  listDevices: vi.fn(async () => [
    { serial: "R5CT62RH88F", model: "SM-S9010", status: "ONLINE", connection_type: "USB" },
    {
      serial: "RF8N21MSW7A",
      connection_addr: "192.168.35.57:39569",
      model: "SM-G9730",
      status: "ONLINE",
      connection_type: "WIFI",
    },
  ]),
}))

interface TaskCreateHandle {
  run: () => Promise<void>
  canRun: boolean
}

function handle(wrapper: ReturnType<typeof mount>): TaskCreateHandle {
  return wrapper.vm as unknown as TaskCreateHandle
}

function workflowSelect(wrapper: ReturnType<typeof mount>) {
  const found = wrapper.findAll("select").find((node) => node.text().includes("请选择已发布工作流"))
  if (!found) throw new Error("missing workflow select")
  return found
}

function deviceSelect(wrapper: ReturnType<typeof mount>) {
  const found = wrapper.findAll("select").find((node) => node.text().includes("请选择设备"))
  if (!found) throw new Error("missing device select")
  return found
}

async function selectWorkflow(wrapper: ReturnType<typeof mount>, id: number): Promise<void> {
  await workflowSelect(wrapper).setValue(String(id))
  await flushPromises()
}

async function pickCases(wrapper: ReturnType<typeof mount>, total = 1): Promise<void> {
  const boxes = wrapper.findAll('input[type="checkbox"]')
  for (let index = 0; index < total; index += 1) await boxes[index].setValue(true)
}

async function pickMaterial(
  wrapper: ReturnType<typeof mount>,
  name = "material.md",
): Promise<void> {
  const file = new File(["# material"], name, { type: "text/markdown" })
  const input = wrapper.find('input[type="file"]')
  Object.defineProperty(input.element, "files", { value: [file], configurable: true })
  await input.trigger("change")
}

describe("Task create dialog", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it("requires a workflow before enabling submit", async () => {
    const wrapper = mount(TaskCreateDialog)
    await flushPromises()
    expect(handle(wrapper).canRun).toBe(false)
    expect(wrapper.text()).toContain("先选择一条已发布工作流")
  })

  it("submits UI workflow with cases and device", async () => {
    const wrapper = mount(TaskCreateDialog)
    await flushPromises()
    await selectWorkflow(wrapper, 7)
    await pickCases(wrapper, 2)
    await deviceSelect(wrapper).setValue("192.168.35.57:39569")
    await flushPromises()
    await handle(wrapper).run()
    await flushPromises()

    expect(runWorkflow).toHaveBeenCalledWith(
      expect.objectContaining({
        workflowId: 7,
        caseIds: ["TC-1", "TC-2"],
        serial: "192.168.35.57:39569",
        material: null,
      }),
    )
    expect(wrapper.emitted("submitted")?.[0]).toEqual([42])
    expect(wrapper.emitted("close")).toHaveLength(1)
  })

  it("submits material workflow without device or cases", async () => {
    const wrapper = mount(TaskCreateDialog)
    await flushPromises()
    await selectWorkflow(wrapper, 8)
    await pickMaterial(wrapper)
    await flushPromises()
    await handle(wrapper).run()
    await flushPromises()

    expect(runWorkflow).toHaveBeenCalledWith(
      expect.objectContaining({
        workflowId: 8,
        caseIds: [],
        serial: "",
        material: expect.any(File),
      }),
    )
  })

  it("blocks UI workflow without device", async () => {
    const wrapper = mount(TaskCreateDialog)
    await flushPromises()
    await selectWorkflow(wrapper, 7)
    await pickCases(wrapper, 1)
    await flushPromises()
    expect(handle(wrapper).canRun).toBe(false)
    expect(wrapper.text()).toContain("先选择设备")
    expect(runWorkflow).not.toHaveBeenCalled()
  })

  it("has no local YAML source on the UI workflow form", async () => {
    const wrapper = mount(TaskCreateDialog)
    await flushPromises()
    await selectWorkflow(wrapper, 7)
    await flushPromises()
    expect(wrapper.text()).not.toContain("本地 YAML")
    expect(wrapper.text()).not.toContain("里程碑 YAML")
    expect(wrapper.text()).toContain("每条勾选的用例各自成一个任务")
  })

  it("puts workflow and device on one row, material workflows single", async () => {
    const wrapper = mount(TaskCreateDialog)
    await flushPromises()

    await selectWorkflow(wrapper, 7)
    await flushPromises()
    const uiRow = wrapper.find(".task-create__row")
    expect(uiRow.classes()).not.toContain("is-single")
    expect(uiRow.findAll("select")).toHaveLength(2)

    await selectWorkflow(wrapper, 8)
    await flushPromises()
    const materialRow = wrapper.find(".task-create__row")
    expect(materialRow.classes()).toContain("is-single")
    expect(materialRow.findAll("select")).toHaveLength(1)
  })

  it("shows an empty state when no published workflow exists", async () => {
    const { listWorkflowOptions } = await import("@/modules/task-list/api/tasks")
    vi.mocked(listWorkflowOptions).mockResolvedValueOnce([])
    const wrapper = mount(TaskCreateDialog)
    await flushPromises()
    expect(wrapper.text()).toContain("还没有可执行的工作流")
    expect(wrapper.findAll("select")).toHaveLength(0)
  })
})
