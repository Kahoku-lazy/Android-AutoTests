import { describe, expect, it } from "vitest"
import { escapeHtml } from "@/shared/helpers/html"

describe("escapeHtml", () => {
  it("转义五个 HTML 敏感字符", () => {
    expect(escapeHtml(`<>&"'`)).toBe("&lt;&gt;&amp;&quot;&#39;")
  })

  it("含标记的名称被转成实体而不是保留标签", () => {
    expect(escapeHtml("<img src=x onerror=alert(1)>")).toBe("&lt;img src=x onerror=alert(1)&gt;")
    expect(escapeHtml("<img src=x onerror=alert(1)>")).not.toContain("<img")
  })

  it("数字与普通中文原样通过", () => {
    expect(escapeHtml(12.35)).toBe("12.35")
    expect(escapeHtml("网关联调")).toBe("网关联调")
    expect(escapeHtml(0)).toBe("0")
  })

  it("空值转空串", () => {
    expect(escapeHtml(null)).toBe("")
    expect(escapeHtml(undefined)).toBe("")
  })
})
