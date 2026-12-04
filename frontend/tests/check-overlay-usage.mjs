import { readdirSync, readFileSync, statSync } from "node:fs"
import { join, relative, sep } from "node:path"

const SRC = join(process.cwd(), "src")

const TEMPLATE_FILES = new Set([
  "shared/components/patterns/ConfirmDialog.vue",
  "shared/components/patterns/DetailDrawer.vue",
  "shared/components/patterns/FormDialog.vue",
  "shared/components/patterns/NoticeDialog.vue",
])

const CONFIRM_FILE = "shared/components/patterns/confirm.ts"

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

const problems = []

for (const file of files) {
  const rel = relative(SRC, file).split(sep).join("/")
  if (GENERATED_FILES.has(rel)) continue
  const lines = readFileSync(file, "utf8").split("\n")
  lines.forEach((line, index) => {
    const trimmed = line.trim()
    if (trimmed.startsWith("//") || trimmed.startsWith("*")) return
    if (line.includes("ElMessageBox") && rel !== CONFIRM_FILE) {
      problems.push(`${rel}:${index + 1}  ElMessageBox 只允许出现在 ${CONFIRM_FILE}`)
    }
    if (/<el-dialog\b|<el-drawer\b/.test(line) && !TEMPLATE_FILES.has(rel)) {
      problems.push(`${rel}:${index + 1}  <el-dialog> / <el-drawer> 只允许出现在四个模板组件`)
    }
  })
}

const style = readFileSync(join(SRC, "style.css"), "utf8")
if (!style.includes(".el-message-box")) {
  problems.push("style.css 缺少 .el-message-box 皮肤")
}

if (problems.length) {
  console.error("[overlay-usage] 失败：" + problems.length + " 处")
  for (const problem of problems) console.error("  " + problem)
  process.exit(1)
}

console.log("[overlay-usage] 通过：确认层与弹层外壳都只有一处实现")
