import MarkdownIt from "markdown-it"

const markdown = new MarkdownIt({
  html: false,
  linkify: true,
  breaks: true,
  typographer: false,
})

markdown.renderer.rules.link_open = (tokens, index, options, _env, self) => {
  tokens[index].attrSet("target", "_blank")
  tokens[index].attrSet("rel", "noopener noreferrer")
  return self.renderToken(tokens, index, options)
}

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
