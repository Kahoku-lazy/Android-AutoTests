import { defineComponent, nextTick } from "vue"
import { flushPromises, mount } from "@vue/test-utils"
import { beforeEach, describe, expect, it, vi } from "vitest"

const confirmMock = vi.hoisted(() => ({ confirmDecision: vi.fn() }))
const routerMock = vi.hoisted(() => ({ push: vi.fn() }))

vi.mock("@/shared/components/patterns/confirm", () => confirmMock)
vi.mock("vue-router", () => ({ useRouter: () => routerMock, useRoute: () => ({ params: {} }) }))
vi.mock("@/modules/task-list/api/tasks", () => ({
  listTasks: vi.fn(),
  submitTask: vi.fn(),
  listDevices: vi.fn(),
  deleteTask: vi.fn(),
  deleteTasks: vi.fn(),
  clearTasks: vi.fn(),
  rerunTask: vi.fn(),
  cancelTask: vi.fn(),
  getTaskStats: vi.fn(),
  fetchTaskReport: vi.fn(),
}))

import TaskBoard from "@/modules/task-list/components/TaskBoard.vue"
import { deleteTasks, listTasks } from "@/modules/task-list/api/tasks"

const AppTableStub = defineComponent({
  name: "AppTable",
  props: ["columns", "dataSource"],
  emits: ["selection-change"],
  template: "<div class='app-table-stub' />",
})

const STUBS = {
  AppTable: AppTableStub,
  TaskStatsStrip: true,
  TaskCreateDialog: true,
  FormDialog: true,
  ControlPager: true,
  ControlSelect: true,
  ControlChip: true,
  AppTooltip: true,
  EmptyState: true,
  ErrorState: true,
}

function makeTask(id: number) {
  return { id, title: `task-${id}`, goal: `goal-${id}`, status: "completed" }
}

function buttonWithText(wrapper: ReturnType<typeof mount>, text: string) {
  const button = wrapper.findAll("button").find((node) => node.text().includes(text))
  if (!button) throw new Error(`找不到按钮：${text}`)
  return button
}

async function mountBoard() {
  const wrapper = mount(TaskBoard, { global: { stubs: STUBS } })
  await flushPromises()
  return wrapper
}

describe("[P0] task board selection", () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(listTasks).mockResolvedValue({
      status: true,
      data: { tasks: [makeTask(1), makeTask(2)], workflows: [] },
    })
    vi.mocked(deleteTasks).mockResolvedValue({ status: true, data: { deleted: 2, failed: 0 } })
    confirmMock.confirmDecision.mockResolvedValue(true)
  })

  it("renders the batch actions disabled without a selection", async () => {
    const wrapper = await mountBoard()

    expect(buttonWithText(wrapper, "删除所选（0）").attributes("disabled")).toBeDefined()
    expect(buttonWithText(wrapper, "调试 · 清空").attributes("disabled")).toBeUndefined()

    wrapper.unmount()
  })

  it("deletes the checked tasks in one request and reloads", async () => {
    const wrapper = await mountBoard()

    wrapper.findComponent(AppTableStub).vm.$emit("selection-change", [makeTask(1), makeTask(2)])
    await nextTick()

    const remove = buttonWithText(wrapper, "删除所选（2）")
    expect(remove.attributes("disabled")).toBeUndefined()

    await remove.trigger("click")
    await flushPromises()

    expect(confirmMock.confirmDecision).toHaveBeenCalledTimes(1)
    expect(vi.mocked(deleteTasks)).toHaveBeenCalledWith([1, 2])
    expect(vi.mocked(listTasks)).toHaveBeenCalledTimes(2)

    wrapper.unmount()
  })

  it("keeps the selection when the confirmation is cancelled", async () => {
    confirmMock.confirmDecision.mockResolvedValue(false)
    const wrapper = await mountBoard()

    wrapper.findComponent(AppTableStub).vm.$emit("selection-change", [makeTask(1)])
    await nextTick()
    await buttonWithText(wrapper, "删除所选（1）").trigger("click")
    await flushPromises()

    expect(vi.mocked(deleteTasks)).not.toHaveBeenCalled()
    expect(buttonWithText(wrapper, "删除所选（1）").attributes("disabled")).toBeUndefined()

    wrapper.unmount()
  })
})
