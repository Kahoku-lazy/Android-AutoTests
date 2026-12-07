import { readdirSync, readFileSync, statSync, writeFileSync } from "node:fs"
import { dirname, join, relative, resolve, sep } from "node:path"

const HERE = dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1"))
const ROOT = resolve(HERE, "..")
const SRC = join(ROOT, "frontend", "src")
const BASELINE = join(ROOT, "frontend", "tests", "overlay-baseline.json")

const CHECK = process.argv.includes("--check")

function walk(dir, out = []) {
  for (const entry of readdirSync(dir)) {
    const full = join(dir, entry)
    if (statSync(full).isDirectory()) walk(full, out)
    else if (/\.(vue|ts)$/.test(entry)) out.push(full)
  }
  return out
}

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

function attrOf(tag, name) {
  const match = tag.match(new RegExp("(?:^|\\s):?" + name + "\\s*=\\s*\"([^\"]*)\""))
  return match ? match[1] : null
}

const files = walk(SRC)
const rel = (file) => relative(SRC, file).split(sep).join("/")

let dialogs = 0
let drawers = 0
let footers = 0
let globalPoppers = 0
const widths = new Set()
const nativeTitles = []
const dialogSites = []

for (const file of files) {
  const text = readFileSync(file, "utf8")
  const name = rel(file)

  for (const match of text.matchAll(/<el-(dialog|drawer)\b/g)) {
    const tag = readTag(text, match.index)
    const closeAt = text.indexOf("</el-" + match[1] + ">", match.index)
    const body = closeAt === -1 ? "" : text.slice(match.index, closeAt)
    if (match[1] === "dialog") dialogs += 1
    else drawers += 1
    if (body.includes("#footer")) footers += 1
    const width = attrOf(tag, "width") ?? attrOf(tag, "size")
    if (width) widths.add(width)
    dialogSites.push({ file: name, kind: match[1], width })
  }

  for (const match of text.matchAll(/:global\(\s*\.el-/g)) {
    globalPoppers += 1
    void match
  }

  for (const match of text.matchAll(/<([a-z][a-z0-9-]*)\b/g)) {
    const tagName = match[1]
    if (tagName.startsWith("el-") || tagName === "iframe") continue
    const tag = readTag(text, match.index)
    if (/(?:^|\s):?title\s*=/.test(tag)) nativeTitles.push(name)
  }
}

const current = {
  files: files.length,
  dialogs,
  drawers,
  footers,
  widths: Array.from(widths).sort(),
  nativeTitles: nativeTitles.length,
  globalPoppers,
}

function header(title) {
  console.log("== " + title + " ==")
}

if (CHECK) {
  let baseline
  try {
    baseline = JSON.parse(readFileSync(BASELINE, "utf8"))
  } catch {
    console.error("[audit-overlays] 基线文件缺失：" + BASELINE)
    console.error("[audit-overlays] 先跑 npm run audit:overlays -- --write 生成基线")
    process.exit(1)
  }

  const growth = []
  for (const key of ["dialogs", "drawers", "footers", "nativeTitles", "globalPoppers"]) {
    if (current[key] > baseline[key]) growth.push(key + "：" + baseline[key] + " → " + current[key])
  }
  if (current.widths.length > baseline.widths.length) {
    growth.push("widths：" + baseline.widths.length + " 种 → " + current.widths.length + " 种")
  }

  header("覆盖层基线检查")
  console.log(JSON.stringify(current, null, 2))

  if (growth.length) {
    console.error("[audit-overlays] 指标增长 " + growth.length + " 处：")
    for (const item of growth) console.error("  " + item)
    console.error("[audit-overlays] 覆盖层只降不增；确需新增请先改本文件并评审基线")
    process.exit(1)
  }

  console.log("[audit-overlays] 通过：没有指标增长")
  process.exit(0)
}

writeFileSync(BASELINE, JSON.stringify(current, null, 2) + "\n")
header("覆盖层基线已写入 " + relative(ROOT, BASELINE))
console.log(JSON.stringify(current, null, 2))
