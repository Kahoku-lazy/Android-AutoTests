import { execFileSync } from "node:child_process"
import { readdirSync, readFileSync, statSync } from "node:fs"
import { dirname, extname, join, relative } from "node:path"
import { fileURLToPath } from "node:url"

const STAGED = process.argv.includes("--staged")
const FRONTEND = join(dirname(fileURLToPath(import.meta.url)), "..")
const FONTS = join(FRONTEND, "public", "fonts")
const FACES = join(FONTS, "fonts.css")
const REGISTRY = JSON.parse(readFileSync(join(FONTS, "font-registry.json"), "utf8"))
const FONT_EXTS = [".woff2", ".woff", ".ttf", ".otf"]
const SOURCE_EXTS = [".css", ".vue", ".ts"]
const CSS_DECL = /font-family\s*:\s*([^;}\n]+)/
const JS_DECL = /fontFamily\s*[:=]\s*(["'`])([^"'`]+)\1/
const FAMILY_LIST = /(["'`])([^"'`\n]{3,})\1/g

const registry = readFileSync(FACES, "utf8")
const aliases = new Set(
  [...registry.matchAll(/@font-face\s*\{[\s\S]*?font-family:\s*"([^"]+)"/g)].map((m) => m[1]),
)
const allowedFiles = new Set(REGISTRY.allowedFiles.map((p) => `/${p}`))
const systemFamilies = new Set(REGISTRY.systemFamilies)
const cssKeywords = new Set(REGISTRY.cssKeywords)
const known = new Set([...aliases, ...systemFamilies])
const problems = []

const rel = (file) => `/${relative(FRONTEND, file).replace(/\\/g, "/")}`
const strip = (raw) => raw.replace(/!important/g, "").trim()
const normalize = (name) =>
  name
    .trim()
    .replace(/^["']|["']$/g, "")
    .trim()
const splitFamilies = (value) => value.split(",").map(normalize).filter(Boolean)
const hint = (path) =>
  allowedFiles.has(path)
    ? `改用 var(--app-font*)，或先把字体登记进 public/fonts/fonts.css 并在 src/shared/styles/tokens.css 加令牌`
    : `该文件不允许出现字体名，改用 var(--app-font*)，字体名只准出现在 ${[...allowedFiles].join(" / ")}`

function walk(dir, exts, out = []) {
  for (const name of readdirSync(dir)) {
    if (name === "node_modules" || name === "dist") continue
    const full = join(dir, name)
    if (statSync(full).isDirectory()) walk(full, exts, out)
    else if (exts === null || exts.includes(extname(full))) out.push(full)
  }
  return out
}

function checkLine(path, text) {
  if (/@font-face/.test(text)) {
    problems.push({
      path,
      line: "—",
      detail: "@font-face 只准在 public/fonts/fonts.css 登记",
      hint: hint(path),
    })
  }
  for (const match of text.matchAll(new RegExp(CSS_DECL.source, "g"))) {
    const value = strip(match[1])
    if (value.startsWith("var(") || cssKeywords.has(value.toLowerCase())) continue
    problems.push({ path, line: "—", detail: `font-family 写死了 "${value}"`, hint: hint(path) })
  }
  for (const match of text.matchAll(new RegExp(JS_DECL.source, "g"))) {
    problems.push({ path, line: "—", detail: `fontFamily 字面量 "${match[2]}"`, hint: hint(path) })
  }
  for (const match of text.matchAll(FAMILY_LIST)) {
    const hit = splitFamilies(match[2]).filter((family) => known.has(family))
    if (hit.length === 0) continue
    if (!allowedFiles.has(path)) {
      problems.push({
        path,
        line: "—",
        detail: `出现字体名 "${hit.join('", "')}"`,
        hint: hint(path),
      })
      continue
    }
    const unknown = splitFamilies(match[2]).filter(
      (family) => !aliases.has(family) && !systemFamilies.has(family),
    )
    if (unknown.length > 0) {
      problems.push({
        path,
        line: "—",
        detail: `字体栈里有未登记族名 "${unknown.join('", "')}"`,
        hint: hint(path),
      })
    }
  }
}

for (const alias of aliases) {
  const block = registry
    .split("@font-face")
    .slice(1)
    .find((b) => b.includes(`"${alias}"`))
  for (const match of block.matchAll(/url\("([^"]+)"\)/g)) {
    const disk = join(FONTS, match[1].replace(/^\.\//, ""))
    if (!statSync(disk, { throwIfNoEntry: false })?.isFile()) {
      problems.push({
        path: "/public/fonts/fonts.css",
        line: "—",
        detail: `${alias} 引用的 ${match[1]} 不存在`,
        hint: "补齐字体文件或修正 src",
      })
    }
  }
}

const tokensFile = `/${REGISTRY.allowedFiles.find((p) => p.endsWith("tokens.css"))}`
const tokens = readFileSync(join(FRONTEND, ...tokensFile.slice(1).split("/")), "utf8")
for (const match of tokens.matchAll(
  /--font-(?:body|hand|mono|card|card-title|card-number|brand)\s*:\s*([^;]+);/g,
)) {
  for (const family of splitFamilies(match[1])) {
    if (family.startsWith("var(")) continue
    if (!known.has(family)) {
      problems.push({
        path: tokensFile,
        line: "—",
        detail: `${match[0].split(":")[0]} 出现未登记族名 "${family}"`,
        hint: "先登记到 fonts.css 或用已登记别名",
      })
    }
  }
}

const materialsFile = `/${REGISTRY.allowedFiles.find((p) => p.endsWith("visual-materials.css"))}`
const materials = readFileSync(join(FRONTEND, ...materialsFile.slice(1).split("/")), "utf8")
for (const match of materials.matchAll(/--font-family-[a-z0-9-]+\s*:\s*([^;]+);/g)) {
  for (const family of splitFamilies(match[1])) {
    if (family.startsWith("var(")) continue
    if (!known.has(family)) {
      problems.push({
        path: materialsFile,
        line: "—",
        detail: `${match[0].split(":")[0]} 出现未登记族名 "${family}"`,
        hint: "先登记到 fonts.css 或用已登记别名",
      })
    }
  }
}

if (STAGED) {
  const root = execFileSync("git", ["-C", FRONTEND, "rev-parse", "--show-toplevel"], {
    encoding: "utf8",
  }).trim()
  const diff = execFileSync(
    "git",
    [
      "-C",
      root,
      "diff",
      "--cached",
      "--unified=0",
      "--no-color",
      "--",
      "frontend/src",
      "frontend/public/fonts",
    ],
    { encoding: "utf8" },
  )
  let current = ""
  for (const line of diff.split(/\r?\n/)) {
    if (line.startsWith("+++ b/")) {
      current = line.slice(6).replace(/^frontend/, "")
      continue
    }
    if (!line.startsWith("+") || line.startsWith("+++")) continue
    if (FONT_EXTS.includes(extname(current)) && !current.startsWith("/public/fonts/")) {
      problems.push({
        path: current,
        line: "—",
        detail: "新增字体文件不在 public/fonts/ 下",
        hint: "字体素材统一放 frontend/public/fonts/",
      })
      continue
    }
    if (!SOURCE_EXTS.includes(extname(current))) continue
    if (current === tokensFile || current === "/public/fonts/fonts.css") continue
    checkLine(current, line.slice(1))
  }
} else {
  for (const file of walk(join(FRONTEND, "src"), SOURCE_EXTS)) {
    const path = rel(file)
    if (path === tokensFile) continue
    checkLine(path, readFileSync(file, "utf8"))
  }
  for (const file of walk(FRONTEND, FONT_EXTS)) {
    if (file.startsWith(FONTS)) continue
    problems.push({
      path: rel(file),
      line: "—",
      detail: "字体文件落在 public/fonts/ 之外",
      hint: "字体素材统一放 frontend/public/fonts/",
    })
  }
}

if (problems.length > 0) {
  const scope = STAGED ? "本次提交" : "全量"
  console.error(`[check-font-rules] ${scope}发现 ${problems.length} 处未授权字体：`)
  for (const problem of problems)
    console.error(`  - ${problem.path}：${problem.detail}\n    → ${problem.hint}`)
  console.error(`\n已登记字体（${aliases.size}）：${[...aliases].join(" / ")}`)
  process.exit(1)
}
console.log(
  `[check-font-rules] 通过（${STAGED ? "本次提交" : "全量"}）：${aliases.size} 个已登记字体 ${[...aliases].join(" / ")}`,
)
