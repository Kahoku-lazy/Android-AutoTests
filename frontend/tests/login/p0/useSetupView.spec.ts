import { beforeEach, describe, expect, it, vi } from "vitest"
import { ElMessage } from "element-plus"
import { createFirstSuperuser } from "@/shared/api/auth"
import { saveSession } from "@/shared/auth/token-storage"
import { useSetupView } from "@/views/SetupView.logic"
import { mountComposable } from "../../helpers/mountComposable"

vi.mock("@/shared/api/auth", () => ({
  createFirstSuperuser: vi.fn(),
}))

vi.mock("element-plus", () => ({
  ElMessage: {
    warning: vi.fn(),
    success: vi.fn(),
  },
}))

vi.mock("@/shared/auth/token-storage", () => ({
  saveSession: vi.fn(),
}))

function fillValid(result: ReturnType<typeof useSetupView>) {
  result.username.value = "  root  "
  result.email.value = "  root@example.com  "
  result.password.value = "  abc123  "
  result.password2.value = "  abc123  "
}

describe("[P0] useSetupView", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it("提交成功：裁剪字段、保存会话并跳转 dashboard", async () => {
    vi.mocked(createFirstSuperuser).mockResolvedValue({
      status: true,
      data: {
        access_token: "a1",
        refresh_token: "r1",
      },
    } as never)

    const { result, router } = await mountComposable(() => useSetupView())
    const push = vi.spyOn(router, "push")
    fillValid(result)

    await result.handleSubmit()

    expect(createFirstSuperuser).toHaveBeenCalledWith(
      "root",
      "abc123",
      "abc123",
      "root@example.com",
    )
    expect(saveSession).toHaveBeenCalledWith("root", "a1", "r1")
    expect(ElMessage.success).toHaveBeenCalled()
    expect(push).toHaveBeenCalledWith("/dashboard")
    expect(result.loading.value).toBe(false)
    expect(result.serverError.value).toBe("")
  })

  it("本地校验不通过：只提示第一条错误，不调用接口也不保存会话", async () => {
    const { result } = await mountComposable(() => useSetupView())
    fillValid(result)
    result.password2.value = "another-pass-123"

    await result.handleSubmit()

    expect(ElMessage.warning).toHaveBeenCalledWith("两次密码不一致")
    expect(createFirstSuperuser).not.toHaveBeenCalled()
    expect(saveSession).not.toHaveBeenCalled()
  })

  it("接口拒绝：写入 serverError，不保存会话也不跳转", async () => {
    vi.mocked(createFirstSuperuser).mockRejectedValue({
      response: {
        status: 409,
        data: { status: false, message: "平台已完成初始化，请直接登录" },
      },
    })

    const { result, router } = await mountComposable(() => useSetupView())
    const push = vi.spyOn(router, "push")
    fillValid(result)

    await result.handleSubmit()

    expect(result.serverError.value).toBe("平台已完成初始化，请直接登录")
    expect(saveSession).not.toHaveBeenCalled()
    expect(push).not.toHaveBeenCalled()
    expect(result.loading.value).toBe(false)
  })
})
