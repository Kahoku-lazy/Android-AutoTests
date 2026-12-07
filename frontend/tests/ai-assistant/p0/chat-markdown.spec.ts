import { describe, expect, it } from "vitest"
import { renderMarkdown } from "@/modules/ai-assistant/helpers/markdown"

describe("Markdown 渲染", () => {
  it("标题与列表成形", () => {
    const html = renderMarkdown("## 范围与假设\n\n- 覆盖对象：电源键\n- 观察点：指示灯")
    expect(html).toContain("<h2>范围与假设</h2>")
    expect(html).toContain("<ul>")
    expect(html).toContain("<li>覆盖对象：电源键</li>")
    expect(html).not.toContain("## 范围与假设")
  })

  it("表格与代码块", () => {
    const html = renderMarkdown(
      "| 模式 | 亮度 |\n| --- | --- |\n| Large | 高 |\n\n```\nadb shell input keyevent 26\n```",
    )
    expect(html).toContain("<table>")
    expect(html).toContain("<th>模式</th>")
    expect(html).toContain("<td>Large</td>")
    expect(html).toContain("<pre><code>adb shell input keyevent 26")
  })

  it("原始 HTML 只当文本", () => {
    const html = renderMarkdown('<img src=x onerror="alert(1)">')
    expect(html).not.toContain("<img")
    expect(html).toContain("&lt;img")
  })

  it("危险协议被丢弃，外链新窗口", () => {
    const dangerous = renderMarkdown("[点我](javascript:alert(1))")
    expect(dangerous).not.toContain('href="javascript:')

    const safe = renderMarkdown("[文档](https://example.com/a)")
    expect(safe).toContain('href="https://example.com/a"')
    expect(safe).toContain('target="_blank"')
    expect(safe).toContain('rel="noopener noreferrer"')
  })

  it("空内容返回空串", () => {
    expect(renderMarkdown("")).toBe("")
    expect(renderMarkdown("   ")).toBe("")
  })
})
