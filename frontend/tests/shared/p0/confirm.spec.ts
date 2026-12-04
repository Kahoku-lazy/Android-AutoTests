import { beforeEach, describe, expect, it, vi } from "vitest"

vi.mock("element-plus", () => ({
  ElMessageBox: { confirm: vi.fn(), prompt: vi.fn() },
}))

import { ElMessageBox } from "element-plus"
import { confirmDecision, confirmInput } from "@/shared/components/patterns/confirm"

const confirmMock = vi.mocked(ElMessageBox.confirm)
const promptMock = vi.mocked(ElMessageBox.prompt)

function lastConfirmOptions(): Record<string, unknown> {
  const calls = confirmMock.mock.calls
  return calls[calls.length - 1][2] as Record<string, unknown>
}

function lastPromptOptions(): Record<string, unknown> {
  const calls = promptMock.mock.calls
  return calls[calls.length - 1][2] as Record<string, unknown>
}

describe("[P0] 确认层", () => {
  beforeEach(() => {
    confirmMock.mockReset()
    promptMock.mockReset()
  })

  it("danger 映射 error 图标、危险按钮与不可点遮罩关闭", async () => {
    confirmMock.mockResolvedValueOnce("confirm" as never)
    const ok = await confirmDecision({
      title: "删除对话",
      message: "删除后不可恢复。",
      severity: "danger",
      confirmText: "删除",
    })
    expect(ok).toBe(true)
    const options = lastConfirmOptions()
    expect(options.type).toBe("error")
    expect(options.confirmButtonClass).toBe("el-button--danger")
    expect(options.closeOnClickModal).toBe(false)
    expect(options.confirmButtonText).toBe("删除")
  })

  it("warning 与 info 用主按钮，不带危险类", async () => {
    confirmMock.mockResolvedValue("confirm" as never)
    await confirmDecision({ title: "停用", message: "可恢复。", severity: "warning" })
    expect(lastConfirmOptions().type).toBe("warning")
    expect(lastConfirmOptions().confirmButtonClass).toBeUndefined()

    await confirmDecision({ title: "提示", message: "无副作用。", severity: "info" })
    expect(lastConfirmOptions().type).toBe("info")
    expect(lastConfirmOptions().confirmButtonClass).toBeUndefined()
  })

  it("用户取消返回 false", async () => {
    confirmMock.mockRejectedValueOnce("cancel")
    const ok = await confirmDecision({
      title: "删除",
      message: "确认？",
      severity: "danger",
      confirmText: "删除",
    })
    expect(ok).toBe(false)
  })

  it("confirmInput 透传校验并返回输入值", async () => {
    promptMock.mockResolvedValueOnce({ value: "注销 3 个账号", action: "confirm" } as never)
    const value = await confirmInput({
      title: "注销账号",
      message: "请输入短语",
      severity: "danger",
      confirmText: "注销",
      expected: "注销 3 个账号",
      validate: () => true,
    })
    expect(value).toBe("注销 3 个账号")
    const validator = lastPromptOptions().inputValidator as (input: string) => true | string
    expect(validator("错误短语")).toBe("请输入「注销 3 个账号」")
    expect(validator("注销 3 个账号")).toBe(true)
  })

  it("confirmInput 取消与短语不符都返回 null", async () => {
    promptMock.mockRejectedValueOnce("cancel")
    expect(
      await confirmInput({
        title: "注销",
        message: "确认",
        severity: "danger",
        confirmText: "注销",
        validate: () => true,
      }),
    ).toBeNull()

    promptMock.mockResolvedValueOnce({ value: "不匹配", action: "confirm" } as never)
    expect(
      await confirmInput({
        title: "注销",
        message: "确认",
        severity: "danger",
        confirmText: "注销",
        expected: "注销 3 个账号",
        validate: () => true,
      }),
    ).toBeNull()
  })
})
