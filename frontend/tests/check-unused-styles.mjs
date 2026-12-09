import { readdirSync, readFileSync, statSync } from "node:fs"
import { join, relative, dirname, resolve } from "node:path"
import { fileURLToPath } from "node:url"

const FRONTEND = join(fileURLToPath(new URL(".", import.meta.url)), "..")
const SRC = process.env.UNUSED_STYLES_SRC || join(FRONTEND, "src")
const EXCEPTIONS_PATH =
  process.env.UNUSED_STYLES_EXCEPTIONS || join(FRONTEND, "tests/style-exceptions.json")

const exceptions = JSON.parse(readFileSync(EXCEPTIONS_PATH, "utf8"))
const allow = (key) => new Set(exceptions[key] || [])

const walk = (dir, exts, out = []) => {
  for (const name of readdirSync(dir)) {
    const full = join(dir, name)
    if (statSync(full).isDirectory()) walk(full, exts, out)
    else if (exts.some((ext) => name.endsWith(ext))) out.push(full)
  }
  return out
}

const rel = (file) => relative(SRC, file).split(/[\\/]/).join("/")
const vueFiles = walk(SRC, [".vue"])
const cssFiles = walk(SRC, [".css"])
const tsFiles = walk(SRC, [".ts"])
const allFiles = [...vueFiles, ...tsFiles, ...cssFiles]
const texts = new Map(allFiles.map((file) => [file, readFileSync(file, "utf8")]))

const problems = []
const warnings = []

const orphanAllow = allow("orphanCss")
const referencedCss = new Set()
const cssSet = new Set(cssFiles.map((file) => resolve(file)))
const addCssRef = (ref, fromFile) => {
  let target
  if (ref.startsWith("@/")) target = resolve(SRC, ref.slice(2))
  else if (ref.startsWith(".")) target = resolve(dirname(fromFile), ref)
  else return
  if (cssSet.has(target)) referencedCss.add(target)
}
for (const [file, text] of texts) {
  const source = text
    .replace(/<!--[\s\S]*?-->/g, "")
    .replace(/\/\*[\s\S]*?\*\//g, "")
    .replace(/^\s*\/\/.*$/gm, "")
  for (const match of source.matchAll(/["']([^"']+\.css)["']/g)) {
    addCssRef(match[1], file)
  }
}
for (const css of cssFiles) {
  const id = rel(css)
  if (referencedCss.has(resolve(css)) || orphanAllow.has(id)) continue
  problems.push(`孤立 CSS 文件没有被任何 .vue/.ts/.css 引用：${id}`)
}

const stripComments = (text) =>
  text.replace(/<!--[\s\S]*?-->/g, "").replace(/\/\*[\s\S]*?\*\//g, "")
const strippedTexts = new Map([...texts].map(([file, text]) => [file, stripComments(text)]))
const importTargets = new Map()
for (const [file, source] of strippedTexts) {
  const targets = new Set()
  for (const match of source.matchAll(/(?:from\s*|import\s*\()\s*["']([^"']+)["']/g)) {
    const spec = match[1]
    let target
    if (spec.startsWith("@/")) target = resolve(SRC, spec.slice(2))
    else if (spec.startsWith(".")) target = resolve(dirname(file), spec)
    if (target) targets.add(target)
  }
  importTargets.set(file, targets)
}
const componentAllow = allow("zeroRefComponents")
for (const file of vueFiles) {
  const id = rel(file)
  if (id === "App.vue" || componentAllow.has(id)) continue
  const target = resolve(file)
  let used = false
  for (const [other, targets] of importTargets) {
    if (other === file) continue
    if (targets.has(target)) {
      used = true
      break
    }
  }
  if (!used) problems.push(`组件没有任何引用：${id}`)
}

const classDefs = new Map()
const parseCss = (text, source) => {
  const css = stripComments(text)
  const root = { children: [], at: true, selector: "" }
  const stack = [root]
  let buffer = ""
  for (let i = 0; i < css.length; i += 1) {
    const char = css[i]
    if (char === "{") {
      const selector = buffer.trim()
      buffer = ""
      const node = { selector, children: [], at: selector.startsWith("@"), source }
      stack[stack.length - 1].children.push(node)
      stack.push(node)
    } else if (char === "}") {
      if (stack.length > 1) stack.pop()
      buffer = ""
    } else if (char === ";") {
      buffer = ""
    } else {
      buffer += char
    }
  }
  const visit = (node) => {
    if (!node.at && node.selector) {
      const deep = /:deep\(|::v-deep|:global\(/.test(node.selector)
      for (const match of node.selector.matchAll(/\.([A-Za-z_][\w-]*)/g)) {
        const name = match[1]
        if (name.startsWith("el-") || name.startsWith("hljs-")) continue
        if (!classDefs.has(name)) classDefs.set(name, [])
        classDefs.get(name).push({ source, deep })
      }
    }
    for (const child of node.children) visit(child)
  }
  visit(root)
}
for (const css of cssFiles) parseCss(texts.get(css), rel(css))
for (const vue of vueFiles) {
  for (const match of texts.get(vue).matchAll(/<style[^>]*>([\s\S]*?)<\/style>/g)) {
    parseCss(match[1], rel(vue))
  }
}

const tagAllow = allow("moduleTagClasses")
const isPrivateTagClass = (name) =>
  ["chip", "badge", "tag", "pill"].some(
    (base) =>
      name === base ||
      name.endsWith(`-${base}`) ||
      name.endsWith(`__${base}`) ||
      name.startsWith(`${base}-`),
  )
for (const [name, defs] of classDefs) {
  if (tagAllow.has(name)) continue
  const moduleDef = defs.find((def) => def.source.startsWith("modules/") && !def.deep)
  const sharedDef = defs.some((def) => def.source.startsWith("shared/"))
  if (moduleDef && !sharedDef && isPrivateTagClass(name)) {
    problems.push(`模块内私有标签类：.${name}（${moduleDef.source}）`)
  }
}

const used = new Set()
const dynamicPrefixes = new Set()
const harvest = (text) => {
  const template = text.match(/<template>([\s\S]*)<\/template>/)?.[1] ?? text
  const scripts = [...text.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map((m) => m[1]).join("\n")
  const scan = (source) => {
    for (const match of source.matchAll(/class="([^"]*)"/g)) {
      for (const token of match[1].split(/\s+/)) if (/^[A-Za-z][\w-]*$/.test(token)) used.add(token)
    }
    for (const match of source.matchAll(/(?::class|v-bind:class)="([^"]*)"/g)) {
      for (const quote of match[1].matchAll(/"([^"]*)"|'([^']*)'/g)) {
        const value = quote[1] ?? quote[2]
        for (const token of value.split(/\s+/)) if (/^[A-Za-z][\w-]*$/.test(token)) used.add(token)
      }
      for (const key of match[1].matchAll(/\b([a-zA-Z][\w-]*)\s*:/g)) used.add(key[1])
      for (const prefix of match[1].matchAll(/([A-Za-z][\w-]*)--?\$\{/g)) {
        dynamicPrefixes.add(prefix[1])
      }
      for (const prefix of match[1].matchAll(/"([A-Za-z][\w-]*-)"\s*\+|'([A-Za-z][\w-]*-)'\s*\+/g)) {
        dynamicPrefixes.add((prefix[1] ?? prefix[2]).replace(/-+$/, ""))
      }
    }
  }
  scan(template)
  scan(scripts)
  for (const match of text.matchAll(/"([^"\n]*)"|'([^'\n]*)'/g)) {
    const value = (match[1] ?? match[2]).trim()
    if (/[{}()<>]/.test(value)) continue
    if (/^[A-Za-z][\w-]*(\s+[A-Za-z][\w-]*)*$/.test(value)) {
      for (const token of value.split(/\s+/)) if (/^[A-Za-z][\w-]*$/.test(token)) used.add(token)
    }
  }
  for (const match of text.matchAll(/`([^`]*)`/g)) {
    for (const part of match[1].split(/\$\{[^}]*\}/)) {
      for (const token of part.split(/\s+/)) if (/^[A-Za-z][\w-]*$/.test(token)) used.add(token)
    }
  }
}
for (const vue of vueFiles) harvest(texts.get(vue))
for (const ts of tsFiles) harvest(texts.get(ts))

const isDynamic = (name) => {
  for (const prefix of dynamicPrefixes) {
    if (prefix && (name.startsWith(`${prefix}--`) || name.startsWith(`${prefix}-`))) return true
  }
  return /-(enter|leave)-(active|from|to)$/.test(name)
}
const unused = []
const classAllow = allow("unusedClasses")
for (const [name, defs] of classDefs) {
  if (used.has(name) || isDynamic(name) || classAllow.has(name)) continue
  if (defs.every((def) => def.deep)) continue
  unused.push(name)
}
warnings.push(`未引用类名 ${unused.length} 个（仅报告，不阻断）`)

const tokenDefs = new Set()
const tokenSources = cssFiles.map((file) => texts.get(file))
for (const vue of vueFiles) {
  for (const match of texts.get(vue).matchAll(/<style[^>]*>([\s\S]*?)<\/style>/g)) {
    tokenSources.push(match[1])
  }
}
for (const source of tokenSources) {
  for (const match of stripComments(source).matchAll(/(--[a-z0-9][\w-]*)\s*:/g)) {
    tokenDefs.add(match[1])
  }
}
const tokenUses = new Set()
for (const [, text] of texts) {
  for (const match of text.matchAll(/var\(\s*(--[a-z0-9][\w-]*)/g)) tokenUses.add(match[1])
  for (const match of text.matchAll(/getPropertyValue\(\s*["'](--[a-z0-9][\w-]*)["']/g)) {
    tokenUses.add(match[1])
  }
}
const unusedTokens = [...tokenDefs].filter(
  (name) => !tokenUses.has(name) && !name.startsWith("--el-"),
)
warnings.push(`未引用令牌 ${unusedTokens.length} 个（仅报告，--el-* 由 Element Plus 内部消费已排除）`)

if (problems.length) {
  console.error(`[unused-styles] 失败 ${problems.length} 项`)
  for (const problem of problems.slice(0, 40)) console.error(`  ${problem}`)
  process.exit(1)
}
for (const warning of warnings) console.log(`[unused-styles] ${warning}`)
if (unused.length) console.log(`  ${unused.slice(0, 20).join(", ")}`)
console.log("[unused-styles] 通过：无孤立 CSS、无 0 引用组件；未引用类名/令牌仅报告")
