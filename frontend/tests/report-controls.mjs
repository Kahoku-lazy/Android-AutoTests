import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs"
import { dirname, join, relative } from "node:path"
import { fileURLToPath } from "node:url"

const FRONTEND = join(dirname(fileURLToPath(import.meta.url)), "..")
const SRC = join(FRONTEND, "src")
const MANIFEST = join(FRONTEND, "tests/controls.manifest.json")
const OUT_DIR = join(FRONTEND, "tests/reports")
const OUT = join(OUT_DIR, "controls-report.md")

const manifest = JSON.parse(readFileSync(MANIFEST, "utf8"))
const adopters = manifest.adopters || {}

function walk(dir, exts, out = []) {
  for (const name of readdirSync(dir)) {
    const full = join(dir, name)
    if (statSync(full).isDirectory()) walk(full, exts, out)
    else if (exts.some((ext) => name.endsWith(ext))) out.push(full)
  }
  return out
}

const rel = (file) => relative(SRC, file).split(/[\\/]/).join("/")

const CONTROL_RE = /\bcontrol-[a-z0-9_-]+\b/g

const modules = readdirSync(join(SRC, "modules")).filter((name) =>
  statSync(join(SRC, "modules", name)).isDirectory(),
)

const rows = []
for (const mod of modules) {
  const dir = join(SRC, "modules", mod)
  const files = walk(dir, [".vue"])
  const controls = new Set()
  const components = new Set()
  let privateKeys = 0
  let textPager = 0
  let dashedKit = 0

  for (const file of files) {
    const text = readFileSync(file, "utf8")
    for (const hit of text.matchAll(/@\/shared\/components\/controls\/([A-Za-z0-9_]+)/g)) {
      components.add(hit[1])
    }
    for (const attr of text.matchAll(/class="([^"]*)"/g)) {
      for (const token of attr[1].split(/\s+/)) {
        if (token.startsWith("control-")) controls.add(token)
      }
    }
    privateKeys += (text.match(/\baction-bar-btn|\bops-action-pill|\bdt--pill\b/g) || []).length
    if (/>\s*上一页\s*</.test(text)) textPager += 1
    if (/sketch-kit/.test(text)) dashedKit += 1
  }

  const adoptedFiles = files.map(rel).filter((file) => adopters[file])
  rows.push({
    mod,
    pages: files.length,
    adopted: adoptedFiles.length,
    controls: [...controls].sort(),
    components: [...components].sort(),
    privateKeys,
    textPager,
    dashedKit,
  })
}

const pad = (value, width) => String(value).padEnd(width)

const lines = [
  "# 列表控制条接入报告",
  "",
  `生成时间：${new Date().toISOString()}`,
  "",
  "| 模块 | Vue 文件 | 已登记 | 池组件 | 控制类 | 私有键类 | 文字翻页 | sketch-kit |",
  "| --- | --- | --- | --- | --- | --- | --- | --- |",
]

for (const row of rows) {
  lines.push(
    `| ${row.mod} | ${row.pages} | ${row.adopted} | ${
      row.components.length ? row.components.join("<br>") : "—"
    } | ${
      row.controls.length ? row.controls.join("<br>") : "—"
    } | ${row.privateKeys} | ${row.textPager} | ${row.dashedKit} |`,
  )
}

const adopted = Object.keys(adopters).length
const usingControls = rows.filter((row) => row.controls.length).length

lines.push(
  "",
  "## 汇总",
  "",
  `- 已登记接入文件：${adopted}`,
  `- 使用控制类的模块：${usingControls} / ${rows.length}`,
  `- 仍用文字翻页的模块：${rows.filter((row) => row.textPager > 0).length}`,
  `- 仍挂 sketch-kit 的模块：${rows.filter((row) => row.dashedKit > 0).length}`,
  "",
)

mkdirSync(OUT_DIR, { recursive: true })
writeFileSync(OUT, lines.join("\n"), "utf8")
console.log(`[controls-report] wrote ${relative(FRONTEND, OUT)}`)
console.log(lines.slice(0, 8).join("\n"))
if (!existsSync(OUT)) process.exit(1)
void pad
