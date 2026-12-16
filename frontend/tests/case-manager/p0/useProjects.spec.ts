import { beforeEach, describe, expect, it, vi } from "vitest"
import { flushPromises } from "@vue/test-utils"
import * as caseApi from "@/modules/case-manager/api"
import { useProjects } from "@/modules/case-manager/composables/useProjects"
import { mountComposable } from "../../helpers/mountComposable"

vi.mock("@/modules/case-manager/api", () => ({
  listProjects: vi.fn(),
  createProject: vi.fn(),
  deleteProject: vi.fn(),
  updateProject: vi.fn(),
}))

describe("[P0] useProjects", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it("loadProjects 成功后空列表触发 isEmpty", async () => {
    vi.mocked(caseApi.listProjects).mockResolvedValue({
      data: { status: true, data: [] },
    })

    const { result, wrapper } = await mountComposable(() => useProjects())
    await result.loadProjects()
    await flushPromises()

    expect(result.projects.value).toEqual([])
    expect(result.isEmpty.value).toBe(true)
    expect(result.loading.value).toBe(false)

    wrapper.unmount()
  })

  it("loadProjects 返回项目时 isEmpty 为 false", async () => {
    vi.mocked(caseApi.listProjects).mockResolvedValue({
      data: {
        status: true,
        data: [
          {
            id: 1,
            name: "制冰机",
            description: "",
            library_kind: "automation",
            created_by: "1",
            created_by_name: "admin",
            created_at: "2026-09-09T12:00:00",
            updated_at: "2026-09-09T12:00:00",
            case_count: 3,
            case_limit: 999,
          },
        ],
      },
    })

    const { result, wrapper } = await mountComposable(() => useProjects())
    await result.loadProjects()
    await flushPromises()

    expect(result.projects.value).toHaveLength(1)
    expect(result.isEmpty.value).toBe(false)

    wrapper.unmount()
  })

  it("editProject 成功后更新列表项目", async () => {
    vi.mocked(caseApi.listProjects).mockResolvedValue({
      data: {
        status: true,
        data: [
          {
            id: 1,
            name: "旧名称",
            description: "旧描述",
            library_kind: "automation",
            created_by: "1",
            created_by_name: "admin",
            created_at: "2026-09-09T12:00:00",
            updated_at: "2026-09-09T12:00:00",
            case_count: 3,
            case_limit: 999,
          },
        ],
      },
    })
    vi.mocked(caseApi.updateProject).mockResolvedValue({
      data: {
        status: true,
        data: {
          id: 1,
          name: "新名称",
          description: "新描述",
          library_kind: "automation",
          created_by: "1",
          created_by_name: "admin",
          created_at: "2026-09-09T12:00:00",
          updated_at: "2026-09-10T12:00:00",
          case_count: 3,
          case_limit: 999,
        },
      },
    })

    const { result, wrapper } = await mountComposable(() => useProjects())
    await result.loadProjects()
    const updated = await result.editProject(1, " 新名称 ", " 新描述 ")

    expect(updated?.name).toBe("新名称")
    expect(caseApi.updateProject).toHaveBeenCalledWith(1, {
      name: "新名称",
      description: "新描述",
    })
    expect(result.projects.value[0].name).toBe("新名称")
    expect(result.projects.value[0].description).toBe("新描述")

    wrapper.unmount()
  })

  it("editProject 空名称时不提交", async () => {
    const { result, wrapper } = await mountComposable(() => useProjects())

    const updated = await result.editProject(1, "   ", "描述")

    expect(updated).toBeNull()
    expect(caseApi.updateProject).not.toHaveBeenCalled()

    wrapper.unmount()
  })
})
