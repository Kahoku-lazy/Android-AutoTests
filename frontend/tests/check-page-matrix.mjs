import { readFileSync, readdirSync, statSync } from "node:fs"
import { join, relative } from "node:path"
import { fileURLToPath } from "node:url"

const FRONTEND = join(fileURLToPath(new URL(".", import.meta.url)), "..")
const SRC = join(FRONTEND, "src")
const matrix = readFileSync(join(FRONTEND, "tests/page-matrix.md"), "utf8")
const matrixPaths = new Set(
  [...matrix.matchAll(/^\|\s*`([^`]+)`\s*\|/gm)].map((match) => match[1]),
)

const walk = (dir, out = []) => {
  for (const name of readdirSync(dir)) {
    const full = join(dir, name)
    if (statSync(full).isDirectory()) walk(full, out)
    else if (name === "routes.ts") out.push(full)
  }
  return out
}

const files = [join(SRC, "router.ts"), ...walk(join(SRC, "modules"))]
const paths = new Set()
for (const file of files) {
  const text = readFileSync(file, "utf8")
  for (const match of text.matchAll(/path:\s*(["'`])([^"'`]+)\1/g)) paths.add(match[2])
}

const missing = [...paths].filter((path) => !matrixPaths.has(path))
if (missing.length) {
  console.error(`[page-matrix] 失败：${missing.length} 条路由未登记`)
  for (const path of missing) console.error(`  ${path}`)
  process.exit(1)
}
console.log(`[page-matrix] 通过：${paths.size} 条路由已登记，页面矩阵 ${relative(FRONTEND, join(FRONTEND, "tests/page-matrix.md"))}`)
