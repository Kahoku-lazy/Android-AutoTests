import MarkdownIt from "markdown-it"
import hljs from "highlight.js/lib/core"
import bash from "highlight.js/lib/languages/bash"
import javascript from "highlight.js/lib/languages/javascript"
import json from "highlight.js/lib/languages/json"
import python from "highlight.js/lib/languages/python"
import typescript from "highlight.js/lib/languages/typescript"

hljs.registerLanguage("bash", bash)
hljs.registerLanguage("javascript", javascript)
hljs.registerLanguage("json", json)
hljs.registerLanguage("python", python)
hljs.registerLanguage("typescript", typescript)

const markdown = new MarkdownIt({
  html: false,
  linkify: true,
  breaks: true,
  typographer: false,
  highlight: (code, language) => {
    const name = language && hljs.getLanguage(language) ? language : ""
    if (!name) return ""
    return hljs.highlight(code, { language: name, ignoreIllegals: true }).value
  },
})

markdown.renderer.rules.link_open = (tokens, index, options, _env, self) => {
  tokens[index].attrSet("target", "_blank")
  tokens[index].attrSet("rel", "noopener noreferrer")
  return self.renderToken(tokens, index, options)
}

markdown.renderer.rules.table_open = () => '<div class="ai-chat__table md-table"><table>\n'
markdown.renderer.rules.table_close = () => "</table></div>\n"

const cache = new Map<string, string>()
const CACHE_LIMIT = 200

export function renderMarkdown(text: string): string {
  const source = String(text || "")
  if (!source.trim()) return ""
  const cached = cache.get(source)
  if (cached !== undefined) return cached
  const html = markdown.render(source)
  if (cache.size >= CACHE_LIMIT) cache.clear()
  cache.set(source, html)
  return html
}
