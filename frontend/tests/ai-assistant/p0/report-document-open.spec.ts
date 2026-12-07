import { beforeEach, describe, expect, it, vi } from "vitest"

const client = vi.hoisted(() => ({ get: vi.fn() }))

vi.mock("@/shared/api-client", () => ({ default: client }))

import { hasReportDocument } from "@/modules/ai-assistant/api/assistants"

describe("[P0] 助手报告分流", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it("有文档时返回 true", async () => {
    client.get.mockResolvedValue({ data: { status: true, data: { schema: "agent-report/1" } } })

    expect(await hasReportDocument("thread-1", "20261203_190000")).toBe(true)
    expect(client.get).toHaveBeenCalledWith("/reports/thread-1/20261203_190000/document/", {
      params: { part: "meta" },
    })
  })

  it("旧版报告没有文档时返回 false", async () => {
    client.get.mockRejectedValue(new Error("404"))

    expect(await hasReportDocument("thread-1", "20261116_180702")).toBe(false)
  })

  it("接口有响应但无数据时返回 false", async () => {
    client.get.mockResolvedValue({ data: { status: false, message: "报告不存在" } })

    expect(await hasReportDocument("thread-1", "missing")).toBe(false)
  })
})
