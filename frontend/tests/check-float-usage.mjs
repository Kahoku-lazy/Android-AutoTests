import { readdirSync, readFileSync, statSync } from "node:fs"
import { join, relative, sep } from "node:path"

const SRC = join(process.cwd(), "src")

const TOOLTIP_FILE = "shared/components/AppTooltip.vue"

const GENERATED_FILES = new Set(["auto-imports.d.ts", "components.d.ts"])

const files = []

function walk(dir) {
  for (const entry of readdirSync(dir)) {
    const full = join(dir, entry)
    if (statSync(full).isDirectory()) walk(full)
    else if (/\.(vue|ts)$/.test(entry)) files.push(full)
  }
}

walk(SRC)

function readTag(text, start) {
  let i = start
  let quote = null
  for (; i < text.length; i++) {
    const ch = text[i]
    if (quote) {
      if (ch === quote && text[i - 1] !== "\\") quote = null
    } else if (ch === '"' || ch === "'") quote = ch
    else if (ch === ">") break
  }
  return text.slice(start, i + 1)
}

const problems = []

for (const file of files) {
  const rel = relative(SRC, file).split(sep).join("/")
  if (GENERATED_FILES.has(rel)) continue
  const text = readFileSync(file, "utf8")
  const lineOf = (index) => text.slice(0, index).split("\n").length

  for (const match of text.matchAll(/<([a-z][a-z0-9-]*)\b/g)) {
    const tag = match[1]
    if (tag.startsWith("el-") || tag === "iframe") continue
    const tagText = readTag(text, match.index)
    if (/(?:^|\s):?title\s*=/.test(tagText)) {
      problems.push(`${rel}:${lineOf(match.index)}  原生 title 只能改用 AppTooltip`)
    }
  }

  for (const match of text.matchAll(/:global\(\s*\.el-popper/g)) {
    problems.push(`${rel}:${lineOf(match.index)}  popper 皮肤只允许声明在 style.css`)
  }

  for (const match of text.matchAll(/<el-tooltip\b/g)) {
    if (rel !== TOOLTIP_FILE) {
      problems.push(`${rel}:${lineOf(match.index)}  <el-tooltip> 只允许出现在 ${TOOLTIP_FILE}`)
    }
  }
}

if (problems.length) {
  console.error("[float-usage] 失败：" + problems.length + " 处")
  for (const problem of problems) console.error("  " + problem)
  process.exit(1)
}

console.log("[float-usage] 通过：tooltip 与 popper 皮肤都只有一处实现")
