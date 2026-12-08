import { readdirSync, readFileSync, statSync, writeFileSync } from "node:fs"
import { dirname, join, relative } from "node:path"
import { fileURLToPath } from "node:url"

const FRONTEND = join(dirname(fileURLToPath(import.meta.url)), "..")
const SRC = join(FRONTEND, "src")

const FONT_FLOOR = 14

const EXTS = [".vue", ".css"]

const CARRIER_EXTS = [".vue", ".css", ".ts", ".js"]

const FONT_SIZE_RE = /font-size:\s*([0-9.]+)px/g

const FONT_SIZE_CAMEL_RE = /\bfontSize:\s*([0-9.]+)/g

const CANVAS_FONT_BASELINE = 18

const CANVAS_FONT_SUBFLOOR = 7

const RADIUS_FIGURE = new Set([
  "0",
  "0 !important",
  "0!important",
  "1px",
  "2px",
  "2px !important",
  "3px",
  "5px",
  "50%",
  "50% !important",
])

const RADIUS_SHAPE = new Set([
  "0 3px 3px 0",
  "0 4px 0 0",
  "3px 5px",
  "8px 16px 6px 14px",
  "14px 20px",
  "18px 26px",
])

const DURATION_EXCEPTION = new Set(["1.4s", "1.5s"])

const TOKENS = join(SRC, "shared/styles/tokens.css")

const MATERIALS = join(SRC, "shared/styles/visual-materials.css")

const MODULE_PREFIX_RE = /^--(ai|case|rg|di|wf|views)-/

const PALETTE_CAP = 103

const MATERIAL_NAME_RE =
  /^--(color-[a-z0-9-]+-ui|px-\d+(?:-\d+)?|rem-\d+|deg-[a-z0-9-]+|pct-\d+|lh-\d+(?:-\d+)?|tracking-[a-z-]+|ms-\d+|ease-[a-z]+|z-\d+|font-weight-\d+|font-family-[a-z0-9-]+)$/

const PALETTE_NAME_RE =
  /^--color-(white|ink|red|orange|yellow|lime|green|teal|cyan|blue|indigo|violet|purple)-\d{2,3}-s\d{2,3}(-a\d{2})?-(bg|text|line|fill|shade|highlight|core|main|glow|particle|iris|reflection)-ui$/

const COLOR_RE = /^(#[0-9a-f]{3,8}|rgba?\([^)]*\))$/i

const EMBEDDED_COLOR_RE = /(#[0-9a-f]{3,8}|rgba?\()/i

function walk(dir, exts = EXTS) {
  const out = []
  for (const name of readdirSync(dir)) {
    const full = join(dir, name)
    if (statSync(full).isDirectory()) out.push(...walk(full, exts))
    else if (exts.some((ext) => name.endsWith(ext))) out.push(full)
  }
  return out
}

function relOf(file) {
  return relative(SRC, file).split(/[\\/]/).join("/")
}

function boundaryOf(rel) {
  const parts = rel.split("/")
  if (parts[0] === "modules") return parts[1]
  return parts[0] === "views" || parts[0] === "shared" ? parts[0] : "root"
}

function isT0File(rel) {
  return rel.startsWith("shared/styles/") || rel === "style.css"
}

function styleBlocks(text) {
  const out = []
  for (const m of text.matchAll(/<style[^>]*>([\s\S]*?)<\/style>/g)) {
    out.push({ css: m[1], startLine: text.slice(0, m.index).split(/\r?\n/).length })
  }
  return out
}

function injectedNames(text) {
  const out = new Set()
  for (const m of text.matchAll(/(['"])(--[a-zA-Z0-9-]+)\1\s*:/g)) out.add(m[2])
  for (const line of text.split(/\r?\n/)) {
    if (!/\bstyle\s*=/.test(line)) continue
    for (const m of line.matchAll(/(--[a-zA-Z0-9-]+)\s*:/g)) out.add(m[1])
  }
  return out
}

function isCommentLine(line) {
  const t = line.trim()
  return (
    t.startsWith("*") ||
    t.startsWith("//") ||
    t.startsWith("/*") ||
    t.startsWith("<!--") ||
    t.startsWith("*/")
  )
}

function carrierRefs(text) {
  const out = []
  text.split(/\r?\n/).forEach((line, index) => {
    if (isCommentLine(line)) return
    for (const m of line.matchAll(/var\((--[a-zA-Z0-9-]+)/g))
      out.push({ name: m[1], line: index + 1 })
  })
  return out
}

function consumptionLiterals(rel, text) {
  const out = []
  const blocks = rel.endsWith(".css") ? [{ css: text, startLine: 1 }] : styleBlocks(text)
  for (const b of blocks) {
    b.css.split(/\r?\n/).forEach((raw, i) => {
      const line = raw.replace(/\/\*[\s\S]*?\*\//g, "")
      if (isCommentLine(line)) return
      for (const m of line.matchAll(/#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)/g)) {
        const head = line.slice(0, m.index)
        const cut = Math.max(head.lastIndexOf(";"), head.lastIndexOf("{"))
        const decl = head.slice(cut + 1).trim()
        if (/^--[a-zA-Z0-9-]+\s*:/.test(decl)) continue
        out.push(rel + ":" + (b.startLine + i) + "  " + m[0])
      }
    })
  }
  return out
}

function scanDeclarations(css) {
  const out = []
  const re = /(--[a-zA-Z0-9-]+)\s*:\s*([^;}]+)/g
  const logical = []
  let buffer = ""
  let startLine = 0
  css.split(/\r?\n/).forEach((line, index) => {
    if (buffer === "") startLine = index + 1
    buffer = buffer === "" ? line : buffer + " " + line.trim()

    if (/(;|\{|\})\s*$/.test(buffer) || /\*\/\s*$/.test(buffer)) {
      logical.push({ text: buffer, line: startLine })
      buffer = ""
    }
  })
  if (buffer !== "") logical.push({ text: buffer, line: startLine })

  for (const entry of logical) {
    re.lastIndex = 0
    let match
    while ((match = re.exec(entry.text)) !== null) {
      const prefix = entry.text.slice(0, match.index)
      if (prefix.trim() !== "") {
        const last = prefix.replace(/\s+$/, "").slice(-1)
        if (last !== "{" && last !== ";") continue
      }
      out.push({ line: entry.line, name: match[1], value: match[2].trim() })
    }
  }
  return out
}

function normalizeColor(value) {
  const s = value.replace(/\s+/g, "").toLowerCase()
  if (/^#[0-9a-f]{3,8}$/.test(s)) {
    let hex = s.slice(1)
    if (hex.length === 3)
      hex = hex
        .split("")
        .map((c) => c + c)
        .join("")
    const channel = (i) => parseInt(hex.slice(i, i + 2), 16)
    const alpha = hex.length === 8 ? parseInt(hex.slice(6, 8), 16) / 255 : 1
    return `rgba(${channel(0)},${channel(2)},${channel(4)},${Number(alpha.toFixed(3))})`
  }
  const m = s.match(/^rgba?\(([\d.]+),([\d.]+),([\d.]+)(?:,([\d.]+))?\)$/)
  if (m)
    return `rgba(${Number(m[1])},${Number(m[2])},${Number(m[3])},${m[4] !== undefined ? Number(m[4]) : 1})`
  return null
}

const violations = []
const canvasFonts = []
for (const file of walk(SRC, CARRIER_EXTS)) {
  const rel = relOf(file)
  const lines = readFileSync(file, "utf8").split(/\r?\n/)
  lines.forEach((text, index) => {
    for (const match of text.matchAll(FONT_SIZE_RE)) {
      const size = Number(match[1])
      if (size < FONT_FLOOR) {
        violations.push({
          file: relative(FRONTEND, file),
          line: index + 1,
          size,
          text: text.trim(),
        })
      }
    }
    for (const match of text.matchAll(FONT_SIZE_CAMEL_RE)) {
      canvasFonts.push({ at: rel + ":" + (index + 1), size: Number(match[1]) })
    }
  })
}

const tokensCss = readFileSync(TOKENS, "utf8")
const materialsCss = readFileSync(MATERIALS, "utf8")
const tokenDecls = scanDeclarations(tokensCss)
const materialDecls = scanDeclarations(materialsCss)
const declared = new Set([...tokenDecls, ...materialDecls].map((d) => d.name))
const hard = []
const composites = []
const colorSeen = new Map()

for (const d of materialDecls) {
  if (!MATERIAL_NAME_RE.test(d.name))
    hard.push(
      `G15 素材库出现非数据名：${d.name} → 只放 --color-*-ui / --px-* / --rem-* / --lh-* / --tracking-* / --ms-* / --ease-* / --z-* / --font-weight-* / --font-family-*`,
    )
  if (d.name.startsWith("--color-")) {
    if (!COLOR_RE.test(d.value)) {
      hard.push(`G1 ${d.name} 不是色值：${d.value}（第 ${d.line} 行）`)
      continue
    }
    const key = normalizeColor(d.value)
    if (colorSeen.has(key))
      hard.push(`G1 同值重复：${d.name} 与 ${colorSeen.get(key)} 都是 ${d.value}`)
    else colorSeen.set(key, d.name)
    if (!PALETTE_NAME_RE.test(d.name))
      hard.push(
        `G9 颜色原子命名不合六段公式：${d.name} → --color-<色相>-<L>-s<S>[-a<alpha>]-<功能>-ui`,
      )
    continue
  }
  if (COLOR_RE.test(d.value)) hard.push(`G2 ${d.name} 直接写了色值 ${d.value}（第 ${d.line} 行）`)
}

for (const d of tokenDecls) {
  if (d.name.startsWith("--color-")) {
    hard.push(`G1 颜色原子只能声明在 visual-materials.css：${d.name}`)
    continue
  }
  if (COLOR_RE.test(d.value)) {
    hard.push(`G2 ${d.name} 直接写了色值 ${d.value}（第 ${d.line} 行）→ 应引用 var(--color-*)`)
    continue
  }
  if (EMBEDDED_COLOR_RE.test(d.value)) composites.push(`${d.name} = ${d.value}（第 ${d.line} 行）`)
  if (MODULE_PREFIX_RE.test(d.name) && !d.value.startsWith("var(")) {
    hard.push(`G3 ${d.name} 应引用主 token 原子，实际=${d.value}`)
  }
}

if (colorSeen.size > PALETTE_CAP)
  hard.push(`G11 颜色原子 ${colorSeen.size} 个，超过调色板上限 ${PALETTE_CAP} 个`)
console.log(`[style-gates] 调色板：在用 ${colorSeen.size} / 上限 ${PALETTE_CAP}`)

const refRe = /var\((--[a-zA-Z0-9-]+)/g
for (const css of [tokensCss, materialsCss]) {
  refRe.lastIndex = 0
  let refMatch
  while ((refMatch = refRe.exec(css)) !== null) {
    if (!declared.has(refMatch[1])) hard.push(`G4 引用了未声明的令牌 ${refMatch[1]} → 静默回退风险`)
  }
}

const hard3 = []

const declSites = new Map()

const moduleLiteralDecls = []
for (const file of walk(SRC)) {
  const rel = relOf(file)
  const text = readFileSync(file, "utf8")
  const blocks = rel.endsWith(".css") ? [{ css: text, startLine: 1 }] : styleBlocks(text)
  for (const b of blocks) {
    for (const d of scanDeclarations(b.css)) {
      const where = isT0File(rel) ? "t0" : boundaryOf(rel)
      if (!declSites.has(d.name)) declSites.set(d.name, new Set())
      declSites.get(d.name).add(where)
      if (MODULE_PREFIX_RE.test(d.name) && !d.value.startsWith("var(")) {
        moduleLiteralDecls.push(
          rel +
            ":" +
            (b.startLine + d.line - 1) +
            "  " +
            d.name +
            " = " +
            d.value +
            " → 应引用 var(--color-*)",
        )
      }
    }
  }
}

const carrierFiles = walk(SRC, CARRIER_EXTS).map((file) => ({
  rel: relOf(file),
  text: readFileSync(file, "utf8"),
}))

const injectedByBoundary = new Map()
for (const { rel, text } of carrierFiles) {
  const boundary = boundaryOf(rel)
  if (!injectedByBoundary.has(boundary)) injectedByBoundary.set(boundary, new Set())
  for (const name of injectedNames(text)) injectedByBoundary.get(boundary).add(name)
}

const danglingRefs = []
const crossBoundaryRefs = []
let carrierTotal = 0
for (const { rel, text } of carrierFiles) {
  const boundary = boundaryOf(rel)
  const injected = injectedByBoundary.get(boundary)
  for (const ref of carrierRefs(text)) {
    carrierTotal++

    if (injected.has(ref.name)) continue
    const sites = declSites.get(ref.name)
    if (!sites || sites.size === 0) {
      danglingRefs.push(rel + ":" + ref.line + "  var(" + ref.name + ") → 全仓无声明")
      continue
    }
    if (!sites.has("t0") && !sites.has(boundary)) {
      crossBoundaryRefs.push(
        rel +
          ":" +
          ref.line +
          "  var(" +
          ref.name +
          ") → 仅声明于 [" +
          [...sites].join(", ") +
          "]，越界借用",
      )
    }
  }
}
if (danglingRefs.length) hard3.push(...danglingRefs.map((r) => "G5 悬空引用 " + r))
if (crossBoundaryRefs.length) hard3.push(...crossBoundaryRefs.map((r) => "G6 跨边界借用 " + r))
if (moduleLiteralDecls.length)
  hard3.push(...moduleLiteralDecls.map((r) => "G7 模块声明持字面量 " + r))

const consumption = []
for (const file of walk(SRC))
  consumption.push(...consumptionLiterals(relOf(file), readFileSync(file, "utf8")))

const geom = []
for (const file of walk(SRC)) {
  const rel = relOf(file)
  const text = readFileSync(file, "utf8")
  const blocks = rel.endsWith(".css") ? [{ css: text, startLine: 1 }] : styleBlocks(text)
  for (const b of blocks) {
    b.css.split(/\r?\n/).forEach((raw, i) => {
      const line = raw.replace(/\/\*[\s\S]*?\*\//g, "")
      if (isCommentLine(line)) return
      const at = rel + ":" + (b.startLine + i)

      for (const m of line.matchAll(/box-shadow\s*:\s*([^;}]+)/g)) {
        for (const layer of m[1].split(",")) {
          const lens = []
          for (const tok of layer
            .trim()
            .replace(/^inset\s+/, "")
            .split(/\s+/)) {
            if (/^-?[\d.]+px$/.test(tok)) {
              lens.push(parseFloat(tok))
              continue
            }
            if (tok === "0") {
              lens.push(0)
              continue
            }
            break
          }
          if (lens.length >= 3 && lens[2] !== 0) {
            geom.push("G12 模糊阴影 " + at + "  " + m[1].trim() + " → 模糊半径必须为 0")
          }
        }
      }

      for (const m of line.matchAll(/border-radius\s*:\s*([^;}]+)/g)) {
        const v = m[1].trim()
        if (/var\(/.test(v) || RADIUS_FIGURE.has(v) || RADIUS_SHAPE.has(v)) continue
        const p = v.split(/\s+/)
        const redundant = p.length === 4 && p[0] === p[2] && p[1] === p[3]
        geom.push(
          "G13 " +
            (redundant ? "等价四值圆角 " : "未登记圆角 ") +
            at +
            "  " +
            v +
            (redundant ? " → 折叠为两值 A B" : " → 改用 --app-radius-* 或登记例外"),
        )
      }

      for (const m of line.matchAll(/(?:transition|animation)\s*:\s*([^;}]+)/g)) {
        const v = m[1].trim()
        if (v === "none") continue
        for (const d of v.matchAll(/\b[\d.]+m?s\b/g)) {
          if (!DURATION_EXCEPTION.has(d[0])) {
            geom.push("G14 动效裸时长 " + at + "  " + v + "（" + d[0] + "）→ 改用 --app-duration-*")
          }
        }
        if (/(?<![\w-])ease(?![\w-])/.test(v)) {
          geom.push("G14 动效裸缓动 " + at + "  " + v + " → 改用 var(--app-ease)")
        }
      }
    })
  }
}

console.log(
  `[style-gates] 批 2 · 素材库：声明 ${materialDecls.length} 条 · 颜色原子 ${colorSeen.size} 个 · 语义层：声明 ${tokenDecls.length} 条`,
)
if (composites.length) {
  console.log("[style-gates] 复合值（内嵌颜色，本期保留字面量并登记）：")
  for (const c of composites) console.log("  " + c)
}
if (hard.length) {
  console.error(`[style-gates] 批 2 硬门禁失败：${hard.length} 处`)
  for (const h of hard.slice(0, 40)) console.error("  " + h)
  process.exit(1)
}

const legacyRe =
  /^--(c-|app-(status|pass|fail|pending|live|offline|error|bg|btn|page|icon|footer|queue|warning|nav|stat|timeline|pushpin|overlay|highlight))/
const legacy = tokenDecls.filter((d) => legacyRe.test(d.name)).length
console.log(
  "[style-gates] 存量清单：场景名/模块名别名 " + legacy + " 条（变更 B 归位目标，只降不增）",
)
console.log(
  "[style-gates] 批 2 通过：颜色原子唯一 + 六段公式（上限 " +
    PALETTE_CAP +
    "）+ 非原子声明无纯色字面量 + 引用完整",
)
console.log(
  "[style-gates] 批 3 · 非样式表载体 " +
    carrierTotal +
    " 处：悬空引用 " +
    danglingRefs.length +
    " · 跨边界借用 " +
    crossBoundaryRefs.length +
    " · 模块声明持字面量 " +
    moduleLiteralDecls.length,
)
if (consumption.length) {
  console.error(`[style-gates] 批 3 硬门禁失败：令牌层外裸色字面量 ${consumption.length} 处`)
  for (const c of consumption.slice(0, 40)) console.error("  " + c)
  console.error("  → 改用 var(--color-*) 或对应令牌")
  process.exit(1)
}
if (hard3.length) {
  console.error("[style-gates] 批 3 硬门禁失败：" + hard3.length + " 处")
  for (const h of hard3.slice(0, 40)) console.error("  " + h)
  process.exit(1)
}
console.log("[style-gates] 批 3 通过：非样式表载体均按边界可解析 + 模块前缀声明值来源于 T0")

console.log(
  "[style-gates] 批 4 · 几何尺度：阴影模糊半径恒为 0 · 圆角取刻度或已登记例外 · 动效时长取令牌",
)
if (geom.length) {
  console.error("[style-gates] 批 4 硬门禁失败：" + geom.length + " 处")
  for (const g of geom.slice(0, 40)) console.error("  " + g)
  process.exit(1)
}
console.log("[style-gates] 批 4 通过：阴影无模糊 + 圆角无未登记字面量 + 动效无未登记裸时长")

const canvasSub = canvasFonts.filter((f) => f.size < FONT_FLOOR)
console.log(
  "[style-gates] 批 1b · 画布字号 " +
    canvasFonts.length +
    " 处（上限 " +
    CANVAS_FONT_BASELINE +
    "；其中 < " +
    FONT_FLOOR +
    "px " +
    canvasSub.length +
    " 处，上限 " +
    CANVAS_FONT_SUBFLOOR +
    "）→ ECharts/VueFlow 图形参数，只降不增、不阻断",
)
if (canvasFonts.length > CANVAS_FONT_BASELINE || canvasSub.length > CANVAS_FONT_SUBFLOOR) {
  console.error("[style-gates] 批 1b 画布字号超上限（只降不增）")
  process.exit(1)
}

if (violations.length === 0) {
  console.log(`[style-gates] 批 1 通过：无 font-size < ${FONT_FLOOR}px 的硬编码`)
} else {
  console.error(
    `[style-gates] 批 1 硬门禁失败：${violations.length} 处 font-size < ${FONT_FLOOR}px`,
  )
  for (const v of violations) {
    console.error(
      "  " + v.file + ":" + v.line + "  " + v.size + "px  → 改用 var(--app-size-14) 或更大的刻度",
    )
  }
  process.exit(1)
}

/* ───────── 批 5 · 令牌值登记（token-layer-split） ───────── */

const TOKEN_VALUES = JSON.parse(readFileSync(join(FRONTEND, "tests/token-values.json"), "utf8"))
const valueSet = new Set(TOKEN_VALUES)
const COLOR_LITERAL_RE = /#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)/g
const tokenFiles = [
  MATERIALS,
  join(SRC, "shared/styles/tokens.css"),
  ...readdirSync(join(SRC, "shared/styles/tokens"))
    .filter((f) => f.endsWith(".css"))
    .map((f) => join(SRC, "shared/styles/tokens", f)),
]
const unregistered = []
for (const f of tokenFiles) {
  const rel = relOf(f)
  for (const m of readFileSync(f, "utf8").matchAll(COLOR_LITERAL_RE)) {
    const v = m[0].replace(/\s+/g, "").toLowerCase()
    if (!valueSet.has(v)) unregistered.push(`${rel}  ${m[0]}`)
  }
}
if (unregistered.length) {
  console.error(`[style-gates] 批 5 失败：令牌层出现 ${unregistered.length} 个未登记色值`)
  for (const u of unregistered.slice(0, 20)) console.error("  " + u)
  console.error("  → 先登记到 frontend/tests/token-values.json")
  process.exit(1)
}

const MODULE_ROOTS = {
  "backdrop": "app-shell--backdrop",
  "ai-assistant": "ai-assistant-page",
  "bug-manager": "bug-workbench",
  "case-manager": "case-workbench",
  "dashboard": "dashboard-workbench",
  "device-pool": "device-workbench",
  "knowledge-search": "knowledge-search-workbench",
  "ops-console": "ops-workbench",
  "report-generator": "report-workbench",
  "serial-log": "serial-log-workbench",
  "task-list": "task-workbench",
}
const scopeProblems = []
for (const f of readdirSync(join(SRC, "shared/styles/tokens")).filter((n) => n.endsWith(".css"))) {
  if (f === "sidebar.css") continue
  const mod = f.replace(/\.css$/, "")
  const root = MODULE_ROOTS[mod]
  if (!root) {
    scopeProblems.push(`tokens/${f} 的文件名不在模块清单内`)
    continue
  }
  const css = readFileSync(join(SRC, "shared/styles/tokens", f), "utf8")
  const selectors = [...css.matchAll(/^\s*([^\n{]+?)\s*\{/gm)].map((m) => m[1].trim())
  for (const s of selectors) {
    if (s !== `.${root}`) scopeProblems.push(`tokens/${f} 的选择器 "${s}" 必须是 .${root}`)
  }
}
if (scopeProblems.length) {
  console.error(`[style-gates] 批 5 失败：模块令牌文件作用域不合规 ${scopeProblems.length} 处`)
  for (const p of scopeProblems.slice(0, 20)) console.error("  " + p)
  process.exit(1)
}

console.log(`[style-gates] 批 5 通过：令牌值已登记 ${valueSet.size} 个 · 模块令牌作用域合规`)

/* ───────── 批 6 · 模块令牌全量自持（页根覆盖 / 模块内零真值） ───────── */

const DECL_LITERAL_RE = /#[0-9a-fA-F]{3,8}\b|rgba?\(|\b\d+(?:\.\d+)?px\b/

const selfContainProblems = []

for (const [mod, root] of Object.entries(MODULE_ROOTS)) {
  if (mod === "backdrop") continue
  const tokenFile = join(SRC, "shared/styles/tokens", mod + ".css")
  try {
    readFileSync(tokenFile, "utf8")
  } catch {
    continue
  }
  const moduleDir = join(SRC, "modules", mod)

  let pageFiles = []
  let routesMissing = false
  try {
    const routesText = readFileSync(join(moduleDir, "routes.ts"), "utf8")
    pageFiles = [...routesText.matchAll(/import\("@\/([^"]+\.vue)"\)/g)].map((m) => m[1])
  } catch {
    routesMissing = true
    pageFiles = []
  }
  if (pageFiles.length === 0) {
    selfContainProblems.push(
      routesMissing
        ? `tokens/${mod}.css 存在但 ${mod}/routes.ts 缺失或不可读，无法校验页根覆盖`
        : `tokens/${mod}.css 存在但 ${mod}/routes.ts 未匹配到任何 @/…vue 动态 import，校验会空过`,
    )
  }
  for (const page of pageFiles) {
    const text = readFileSync(join(SRC, page), "utf8")
    const at = text.indexOf("<template>")
    const rootTag =
      at === -1 ? null : text.slice(at).match(/^<template>\s*<[a-zA-Z][\w-]*([^>]*)>/s)
    const classAttr = rootTag ? rootTag[1].match(/(?:^|\s)class="([^"]*)"/) : null
    const classes = classAttr ? classAttr[1].split(/\s+/) : []
    if (!classes.includes(root))
      selfContainProblems.push(`tokens/${mod}.css 的作用域 .${root} 未覆盖路由页 ${page}`)
  }

  for (const file of walk(moduleDir)) {
    const rel = relOf(file)
    const text = readFileSync(file, "utf8")
    const blocks = rel.endsWith(".css") ? [{ css: text, startLine: 1 }] : styleBlocks(text)
    for (const b of blocks) {
      for (const d of scanDeclarations(b.css)) {
        if (!DECL_LITERAL_RE.test(d.value)) continue
        selfContainProblems.push(
          `modules/** 内的 ${d.name} 持字面量 ${d.value}（${rel}:${b.startLine + d.line - 1}）`,
        )
      }
    }
  }
}

/* 批 6b · modules/** 不得重定义令牌层变量：值必须落在 tokens/{module}.css */

const TOKEN_REDECL_RE =
  /^--(?:app-|comp-|color-|c-|ink$|paper$|font-|space-|radius-|shadow-|duration-|ease$|size-|z-)/

const TOKEN_REDECL_BASELINE = new Map([
  ["modules/ai-assistant/chat.style.css", 3],
  ["modules/ai-assistant/index.vue", 3],
])

const redeclared = new Map()

for (const file of walk(join(SRC, "modules"))) {
  const rel = relOf(file)
  const text = readFileSync(file, "utf8")
  const blocks = rel.endsWith(".css") ? [{ css: text, startLine: 1 }] : styleBlocks(text)
  for (const b of blocks) {
    for (const d of scanDeclarations(b.css)) {
      if (!TOKEN_REDECL_RE.test(d.name)) continue
      redeclared.set(rel, (redeclared.get(rel) || 0) + 1)
    }
  }
}

for (const [rel, count] of redeclared) {
  const allowed = TOKEN_REDECL_BASELINE.get(rel) || 0
  if (count <= allowed) continue
  selfContainProblems.push(
    `modules/** 重定义了令牌变量（${rel}：${count} 处，基线 ${allowed}）——值应落在 shared/styles/tokens/{module}.css，模块内只用 var() 消费`,
  )
}

/* 批 6c · 模块令牌只覆盖差异值：与平台同值必须继承，不得重复声明 */

const T0_VALUES = new Map([...materialDecls, ...tokenDecls].map((d) => [d.name, d.value]))

function resolveTokenValue(value, scope = T0_VALUES, depth = 0) {
  if (depth > 8) return value
  return value.replace(/var\((--[a-zA-Z0-9-]+)\)/g, (all, name) => {
    if (scope.has(name)) return resolveTokenValue(scope.get(name), scope, depth + 1)
    if (T0_VALUES.has(name)) return resolveTokenValue(T0_VALUES.get(name), T0_VALUES, depth + 1)
    return all
  })
}

const sameValueOverrides = []
for (const f of readdirSync(join(SRC, "shared/styles/tokens")).filter(
  (n) => n.endsWith(".css") && n !== "sidebar.css",
)) {
  const rel = `shared/styles/tokens/${f}`
  const css = readFileSync(join(SRC, "shared/styles/tokens", f), "utf8")
  const declarations = scanDeclarations(css)
  const moduleScope = new Map(declarations.map((d) => [d.name, d.value]))
  for (const d of declarations) {
    if (!T0_VALUES.has(d.name)) continue
    const moduleValue = resolveTokenValue(d.value, moduleScope)
      .toLowerCase()
      .replace(/\s+/g, " ")
      .trim()
    const t0Value = resolveTokenValue(T0_VALUES.get(d.name))
      .toLowerCase()
      .replace(/\s+/g, " ")
      .trim()
    if (moduleValue === t0Value) {
      sameValueOverrides.push(`${rel}:${d.line}  ${d.name} 与平台同值，应删除改为继承`)
    }
  }
}
if (sameValueOverrides.length) {
  selfContainProblems.push(...sameValueOverrides)
}

/* 批 6d · 素材库之外不得出现原始颜色与裸 px */

const rawOutsideMaterials = []
for (const file of [
  TOKENS,
  ...readdirSync(join(SRC, "shared/styles/tokens"))
    .filter((n) => n.endsWith(".css"))
    .map((n) => join(SRC, "shared/styles/tokens", n)),
  join(SRC, "style.css"),
]) {
  const rel = relOf(file)
  readFileSync(file, "utf8")
    .split(/\r?\n/)
    .forEach((line, index) => {
      if (/^\s*@/.test(line)) return
      const code = line.replace(/\/\*[\s\S]*?\*\//g, "")
      if (!code.trim() || code.trim().startsWith("//")) return
      const colon = code.indexOf(":")
      const declaration = colon === -1 ? "" : code.slice(colon + 1)
      if (/#[0-9a-fA-F]{3,8}\b|rgba?\(/.test(declaration))
        rawOutsideMaterials.push(`${rel}:${index + 1}  原始色值 → 移入 visual-materials.css`)
      for (const m of code.matchAll(/\b(\d+(?:\.\d+)?)px\b/g)) {
        if (m[1] !== "0")
          rawOutsideMaterials.push(`${rel}:${index + 1}  ${m[0]} → 改用 var(--px-*)`)
      }
    })
}
if (rawOutsideMaterials.length) selfContainProblems.push(...rawOutsideMaterials)
if (selfContainProblems.length) {
  console.error(`[style-gates] 批 6 硬门禁失败：${selfContainProblems.length} 处`)
  for (const p of selfContainProblems.slice(0, 40)) console.error("  " + p)
  process.exit(1)
}
console.log(
  "[style-gates] 批 6 通过：模块令牌页根覆盖全部路由页 · modules/** 声明无真值 · 模块内不重定义令牌",
)

/* ───────── 批 7 · 控制条清单（类名 / 变体 / 登记 / 可读名） ───────── */

const CONTROL_MANIFEST = JSON.parse(
  readFileSync(join(FRONTEND, "tests/controls.manifest.json"), "utf8"),
)
const CONTROL_ADOPTERS = CONTROL_MANIFEST.adopters || {}
const CONTROL_ALLOWED = new Set(Object.keys(CONTROL_MANIFEST.classes))
for (const [base, meta] of Object.entries(CONTROL_MANIFEST.classes)) {
  for (const variant of meta.variants || []) CONTROL_ALLOWED.add(base + variant)
}

const controlProblems = []

for (const file of Object.keys(CONTROL_ADOPTERS)) {
  try {
    readFileSync(join(SRC, file))
  } catch {
    controlProblems.push(`登记页面不存在：${file}`)
  }
}

const controlsCss = readFileSync(join(SRC, "shared/styles/controls.css"), "utf8")
const cssControlClasses = new Set(
  [...controlsCss.matchAll(/\.(control-[a-z0-9_-]+)/g)].map((m) => m[1]),
)
for (const name of CONTROL_ALLOWED) {
  if (!cssControlClasses.has(name)) controlProblems.push(`清单登记但样式未实现：.${name}`)
}
for (const name of cssControlClasses) {
  if (!CONTROL_ALLOWED.has(name)) controlProblems.push(`样式实现但清单未登记：.${name}`)
}

const ICON_TAG_RE = /<[a-zA-Z][\w-]*[^>]*class="[^"]*control-key--(?:icon|lg)[^"]*"[^>]*>/g

for (const file of walk(join(SRC, "modules"), [".vue"])) {
  const rel = relOf(file)
  const text = readFileSync(file, "utf8")
  const hits = new Set()
  for (const attr of text.matchAll(/class="([^"]*)"/g)) {
    for (const token of attr[1].split(/\s+/)) {
      if (token.startsWith("control-")) hits.add(token)
    }
  }
  if (!hits.size) continue
  if (!CONTROL_ADOPTERS[rel]) controlProblems.push(`未登记就使用控制类：${rel}`)
  for (const hit of hits) {
    if (!CONTROL_ALLOWED.has(hit)) controlProblems.push(`未登记的控制类 .${hit}（${rel}）`)
  }
  for (const tag of text.match(ICON_TAG_RE) || []) {
    if (!/aria-label="/.test(tag)) {
      controlProblems.push(`图标键缺 aria-label（${rel}）`)
    }
  }
}

const CONTROL_COMPONENTS = CONTROL_MANIFEST.components || {}

for (const [name, meta] of Object.entries(CONTROL_COMPONENTS)) {
  const componentPath = join(SRC, meta.file)
  let componentText = ""
  try {
    componentText = readFileSync(componentPath, "utf8")
  } catch {
    controlProblems.push(`控件组件文件不存在：${name} → ${meta.file}`)
    continue
  }
  for (const cls of meta.classes || []) {
    if (!CONTROL_ALLOWED.has(cls)) controlProblems.push(`组件 ${name} 登记了未实现的类：${cls}`)
  }
  const styleBlock = componentText.match(/<style[^>]*>([\s\S]*?)<\/style>/)
  if (styleBlock && /\b\d+(?:\.\d+)?px\b/.test(styleBlock[1])) {
    controlProblems.push(`组件 ${name} 的样式含几何字面量：${meta.file}`)
  }
}

const CONTROL_IMPORT_RE = /@\/shared\/components\/controls\/([A-Za-z0-9_]+)/g

for (const file of walk(join(SRC, "modules"), [".vue"])) {
  const rel = relOf(file)
  const text = readFileSync(file, "utf8")
  const imports = new Set([...text.matchAll(CONTROL_IMPORT_RE)].map((m) => m[1]))
  if (!imports.size) continue
  const classTokens = new Set()
  for (const attr of text.matchAll(/class="([^"]*)"/g)) {
    for (const token of attr[1].split(/\s+/)) classTokens.add(token)
  }
  for (const name of imports) {
    const meta = CONTROL_COMPONENTS[name]
    if (!meta) {
      controlProblems.push(`使用了未登记的控件组件 ${name}（${rel}）`)
      continue
    }
    for (const replaced of meta.replaces || []) {
      if (classTokens.has(replaced)) {
        controlProblems.push(`已用 ${name} 仍写私有关键类 .${replaced}（${rel}）`)
      }
    }
  }
}
if (controlProblems.length) {
  console.error(`[style-gates] 批 7 硬门禁失败：${controlProblems.length} 处`)
  for (const p of controlProblems.slice(0, 40)) console.error("  " + p)
  process.exit(1)
}
console.log("[style-gates] 批 7 通过：控制类清单一致 · 接入文件已登记 · 图标键可读名齐全")

/* ───────── 批 8 · 软口径字面量基线（按文件、只降不增） ───────── */

const SOFT_GROUPS = [
  ["spacing", /^(padding|margin|gap|row-gap|column-gap|top|right|bottom|left|inset)(-[a-z0-9]+)?$/],
  ["size", /^(width|height|min-width|min-height|max-width|max-height|flex-basis)$/],
  ["typography", /^(line-height|letter-spacing)$/],
  ["border", /^(border(-[a-z]+)?-width|border-width|outline|outline-width|outline-offset)$/],
  ["zIndex", /^z-index$/],
]

const SOFT_ALLOWED =
  /^(0|0px|auto|100%|1fr|none|inherit|initial|unset|currentcolor|min-content|max-content|fit-content)$/i

function stripVars(value) {
  let out = ""
  let i = 0
  while (i < value.length) {
    const start = value.indexOf("var(", i)
    if (start === -1) {
      out += value.slice(i)
      break
    }
    out += value.slice(i, start)
    let depth = 0
    let j = start + 3
    for (; j < value.length; j++) {
      if (value[j] === "(") depth++
      else if (value[j] === ")") {
        depth--
        if (depth === 0) break
      }
    }
    i = j + 1
  }
  return out
}

function softCounts() {
  const counts = {}
  for (const file of walk(SRC)) {
    const rel = relOf(file)
    if (
      rel.startsWith("shared/styles/tokens") ||
      rel === "shared/styles/visual-materials.css" ||
      rel === "style.css"
    )
      continue
    const text = readFileSync(file, "utf8")
    const blocks = rel.endsWith(".css") ? [{ css: text, startLine: 1 }] : styleBlocks(text)
    for (const b of blocks) {
      b.css.split(/\r?\n/).forEach((raw) => {
        const line = raw.replace(/\/\*[\s\S]*?\*\//g, "")
        const t = line.trim()
        if (!t || t.startsWith("@") || t.startsWith("//") || t.startsWith("*")) return
        for (const m of line.matchAll(/([a-zA-Z-]+)\s*:\s*([^;}]+)/g)) {
          const prop = m[1].toLowerCase()
          const group = SOFT_GROUPS.find(([, re]) => re.test(prop))
          if (!group) continue
          const value = m[2].trim().replace(/\s*!important\s*$/i, "")
          if (!value || SOFT_ALLOWED.test(value)) continue
          if (value.split(/\s+/).every((token) => SOFT_ALLOWED.test(token))) continue
          if (!/\d/.test(value)) continue
          if (
            !/\d+(?:\.\d+)?px/.test(value) &&
            (/%|vh|vw|vmin|vmax|fr/.test(value) || /^calc\(/.test(value))
          )
            continue
          const stripped = stripVars(value)
          if (!/\d/.test(stripped)) continue
          if (group[0] !== "typography" && group[0] !== "zIndex") {
            if (!/\d+(?:\.\d+)?(?:px|em)/.test(stripped)) continue
          }
          counts[rel] = counts[rel] || {}
          counts[rel][group[0]] = (counts[rel][group[0]] || 0) + 1
        }
      })
    }
  }
  return counts
}

const SOFT_BASELINE_PATH = join(FRONTEND, "tests/style-literal-baseline.json")
const SOFT_CATEGORIES = SOFT_GROUPS.map(([name]) => name)

function writeSoftBaseline(counts, force) {
  let previous = { version: 1, files: {} }
  try {
    previous = JSON.parse(readFileSync(SOFT_BASELINE_PATH, "utf8"))
  } catch {
    previous = { version: 1, files: {} }
  }
  const files = {}
  let refused = 0
  for (const rel of Object.keys(counts).sort()) {
    files[rel] = {}
    for (const category of SOFT_CATEGORIES) {
      const actual = counts[rel][category] || 0
      const before = previous.files?.[rel]?.[category] || 0
      if (!force && actual > before) {
        files[rel][category] = before
        refused += actual - before
      } else {
        files[rel][category] = actual
      }
    }
  }
  writeFileSync(SOFT_BASELINE_PATH, JSON.stringify({ version: 1, files }, null, 2) + "\n")
  return { refused }
}

if (process.argv.includes("--update-baseline")) {
  const counts = softCounts()
  const { refused } = writeSoftBaseline(counts, process.argv.includes("--force"))
  const total = Object.values(counts).reduce(
    (s, c) => s + SOFT_CATEGORIES.reduce((n, k) => n + (c[k] || 0), 0),
    0,
  )
  if (refused > 0) {
    console.log(`[style-gates] 拒绝抬高基线 ${refused} 处（只降不增）；确需放宽请加 --force`)
  }
  console.log(
    `[style-gates] 已写入软口径基线：${Object.keys(counts).length} 个文件 / ${total} 处 → tests/style-literal-baseline.json`,
  )
  process.exit(0)
}

const softViolations = []
let softTotal = 0
const actualSoft = softCounts()
let baseline = { version: 1, files: {} }
let baselineMissing = false
try {
  baseline = JSON.parse(readFileSync(SOFT_BASELINE_PATH, "utf8"))
} catch {
  baselineMissing = true
}
if (baselineMissing) {
  console.error("[style-gates] 批 8 失败：缺少 tests/style-literal-baseline.json")
  console.error("  → 先运行 node tests/check-style-gates.mjs --update-baseline 生成基线")
  process.exit(1)
}
for (const rel of new Set([...Object.keys(actualSoft), ...Object.keys(baseline.files || {})])) {
  const actual = actualSoft[rel] || {}
  const base = (baseline.files || {})[rel] || {}
  for (const cat of SOFT_CATEGORIES) {
    const a = actual[cat] || 0
    const b = base[cat] || 0
    softTotal += a
    if (a > b) softViolations.push(`批 8 软口径字面量新增 ${rel} [${cat}] ${b} → ${a}`)
    else if (a < b) console.log(`[style-gates] 可下调基线 ${rel} [${cat}] ${b} → ${a}`)
  }
}
if (softViolations.length) {
  console.error(`[style-gates] 批 8 硬门禁失败：${softViolations.length} 处软口径新增`)
  for (const v of softViolations.slice(0, 40)) console.error("  " + v)
  console.error("  → 优先改用令牌；收口后运行 --update-baseline 下调基线")
  process.exit(1)
}
console.log(`[style-gates] 批 8 通过：软口径字面量 ${softTotal} 处均在基线内（只降不增）`)

/* ───────── 批 9 · 非令牌层自定义属性不得持有真值 ───────── */

const customPropViolations = []
for (const file of walk(SRC)) {
  const rel = relOf(file)
  if (
    rel.startsWith("shared/styles/tokens") ||
    rel === "shared/styles/visual-materials.css" ||
    rel === "style.css"
  )
    continue
  const text = readFileSync(file, "utf8")
  const blocks = rel.endsWith(".css") ? [{ css: text, startLine: 1 }] : styleBlocks(text)
  for (const b of blocks) {
    for (const d of scanDeclarations(b.css)) {
      if (!d.name.startsWith("--")) continue
      const hasColor = /#[0-9a-fA-F]{3,8}\b|rgba?\(/.test(d.value)
      const hasPx = /\b(?!0px)\d*\.?\d+px\b/i.test(d.value)
      if (hasColor || hasPx) {
        customPropViolations.push(
          `${rel}:${d.line}  ${d.name} = ${d.value.trim().replace(/\s+/g, " ")}`,
        )
      }
    }
  }
}
if (customPropViolations.length) {
  console.error(
    `[style-gates] 批 9 硬门禁失败：${customPropViolations.length} 处自定义属性持有真值`,
  )
  for (const v of customPropViolations.slice(0, 40)) console.error("  " + v)
  console.error("  → 真值移入令牌层，消费处只写 var()/calc()/color-mix() 派生式")
  process.exit(1)
}
console.log("[style-gates] 批 9 通过：非令牌层自定义属性无颜色/px 真值")

/* ───────── 批 10 · 脚本侧颜色只允许出现在图表色表白名单 ───────── */

const TS_COLOR_WHITELIST = new Set([
  "modules/dashboard/helpers/chartTheme.ts",
  "modules/bug-manager/helpers/bugDistribution.ts",
  "modules/task-list/helpers/task-stats.ts",
  "shared/helpers/report-html.ts",
])

const scriptColorViolations = []
for (const file of walk(SRC, [".ts", ".js", ".vue"])) {
  const rel = relOf(file)
  if (TS_COLOR_WHITELIST.has(rel)) continue
  const text = readFileSync(file, "utf8")
  if (rel.endsWith(".vue")) {
    for (const script of text.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)) {
      for (const m of script[1].matchAll(/#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)/g)) {
        scriptColorViolations.push(`${rel}  <script>  ${m[0]}`)
      }
    }
    continue
  }
  text.split(/\r?\n/).forEach((line, index) => {
    for (const m of line.matchAll(/#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)/g)) {
      scriptColorViolations.push(`${rel}:${index + 1}  ${m[0]}`)
    }
  })
}
if (scriptColorViolations.length) {
  console.error(`[style-gates] 批 10 硬门禁失败：${scriptColorViolations.length} 处脚本色值`)
  for (const v of scriptColorViolations.slice(0, 40)) console.error("  " + v)
  console.error(
    "  → 色值登记到令牌层并以 var() 引用；图表色表只允许 3 个白名单文件，沙箱文档外壳 1 个；.vue 的 <script> 同样计入",
  )
  process.exit(1)
}
console.log("[style-gates] 批 10 通过：脚本色值仅存在于 3 个图表色表 + 1 个沙箱文档外壳")
