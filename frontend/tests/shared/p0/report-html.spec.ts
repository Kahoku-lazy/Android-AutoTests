import { describe, expect, it } from "vitest"
import { buildSandboxedReportDocument } from "@/shared/helpers/report-html"

describe("[P0] 旧式 HTML 报告沙箱", () => {
  it("报告正文放进无同源权限的 iframe", () => {
    const doc = buildSandboxedReportDocument("<h1>ok</h1>")

    expect(doc).toContain('<iframe sandbox="allow-scripts allow-popups"')
    expect(doc).not.toContain("allow-same-origin")
  })

  it("报告正文按属性转义，不能跳出 srcdoc", () => {
    const doc = buildSandboxedReportDocument('<script>alert("x")</script>')

    expect(doc).toContain("&lt;script&gt;")
    expect(doc).toContain("&quot;x&quot;")
    expect(doc).not.toContain("<script>alert")
  })
})
