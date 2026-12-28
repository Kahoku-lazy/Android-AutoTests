import { beforeEach, describe, expect, it, vi } from "vitest"
import { flushPromises, mount } from "@vue/test-utils"

const api = vi.hoisted(() => ({
  getProjectSheet: vi.fn(),
  copyRow: vi.fn(),
  createRow: vi.fn(),
  deleteRow: vi.fn(),
  importProjectYaml: vi.fn(),
  saveSheetView: vi.fn(),
  updateRow: vi.fn(),
}))

const message = vi.hoisted(() => ({
  success: vi.fn(),
  warning: vi.fn(),
  error: vi.fn(),
}))

vi.mock("@/modules/case-manager/api", () => api)
vi.mock("element-plus", () => ({
  ElMessage: message,
  ElMessageBox: { confirm: vi.fn(), prompt: vi.fn() },
}))
vi.mock("vue-router", () => ({
  useRoute: () => ({ params: { projectId: "1" }, fullPath: "/cases/projects/1" }),
  onBeforeRouteLeave: () => {},
}))

import ProjectSheet from "@/modules/case-manager/ProjectSheet.vue"

const AppTableStub = {
  props: ["columns", "dataSource"],
  template: `<div class="stub-table">
    <div v-for="row in dataSource" :key="row.id" class="stub-row">
      <slot name="cell-actions" :row="row" />
    </div>
  </div>`,
}

const stubs = {
  WorkbenchHeader: { props: ["title"], template: "<header />" },
  WorkbenchCrumbs: { template: "<nav />" },
  SkeletonCard: true,
  ErrorState: true,
  EmptyState: true,
  SheetToolbar: { template: "<div />" },
  SheetRowDrawer: true,
  AppTable: AppTableStub,
  AppTooltip: { template: "<span><slot /></span>" },
}

const ROW = {
  id: "TC-1",
  project_id: 1,
  title: "开关功能",
  priority: "P1",
  system: "ANDROID",
  business_type: "appliance",
  module: "开关",
  precondition: "",
  steps: [{ id: 1, action: "打开", assertion: "可见" }],
  step_count: 1,
  sort_order: 0,
  updated_at: "2026-12-28T00:00:00Z",
}

const COPIED_ROW = {
  ...ROW,
  id: "TC-2",
  title: "开关功能 副本",
  sort_order: 1,
}

const SHEET = {
  project: {
    id: 1,
    name: "回归",
    library_kind: "automation",
    case_count: 1,
    case_limit: 999,
  },
  rows: [ROW],
  view: {
    hidden_columns: [],
    filters: {},
    sort: { field: "sort_order", direction: "asc" },
    group_by: "",
  },
}

describe("[P0] 用例复制", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it("点击行内复制按钮调用复制接口并刷新用例表", async () => {
    api.getProjectSheet.mockResolvedValue({ data: { status: true, data: SHEET } })
    api.copyRow.mockResolvedValue({ data: { status: true, data: COPIED_ROW } })
    const wrapper = mount(ProjectSheet, { global: { stubs } })
    await flushPromises()

    const copyButton = wrapper
      .findAll("button")
      .find((button) => button.text().trim() === "复制")
    expect(copyButton).toBeTruthy()

    await copyButton!.trigger("click")
    await flushPromises()

    expect(api.copyRow).toHaveBeenCalledWith(1, "TC-1")
    expect(api.getProjectSheet).toHaveBeenCalledTimes(2)
    expect(message.success).toHaveBeenCalledWith("已复制为「开关功能 副本」")
    wrapper.unmount()
  })
})
