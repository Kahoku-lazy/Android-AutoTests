// @ts-nocheck — 本文件用 node:fs 读源码校验 CSS 契约，不纳入浏览器 DOM 类型
import { readFileSync } from "node:fs"
import { dirname, resolve } from "node:path"
import { fileURLToPath } from "node:url"
import { describe, expect, it } from "vitest"

const HERE = dirname(fileURLToPath(import.meta.url))
const SIDEBAR_CSS = resolve(HERE, "../../../src/shared/components/AppSidebar.style.css")
const TOKENS_CSS = resolve(HERE, "../../../src/shared/styles/tokens.css")

const MATERIALS_CSS = resolve(HERE, "../../../src/shared/styles/visual-materials.css")

const TYPO_PROPS = new Set([
  "font-family",
  "font-size",
  "font-weight",
  "color",
  "line-height",
  "letter-spacing",
])

interface Rule {
  selector: string
  body: string
}

interface Declaration {
  prop: string
  value: string
}

function declarations(body: string): Declaration[] {
  const out: Declaration[] = []
  for (const raw of body.split(";")) {
    const at = raw.indexOf(":")
    if (at < 0) continue
    const prop = raw.slice(0, at).trim()
    const value = raw
      .slice(at + 1)
      .replace(/!important\s*/g, "")
      .trim()
    if (!prop || !value) continue
    out.push({ prop, value })
  }
  return out
}

function stripMedia(css: string): string {
  return css.replace(/@media[^{]*\{(?:[^{}]|\{[^{}]*\})*\}/g, "")
}

function rulesOf(css: string): Rule[] {
  const out: Rule[] = []
  const pattern = /([^{}]+)\{([^{}]*)\}/g
  let match: RegExpExecArray | null = pattern.exec(css)
  while (match) {
    const body = match[2]
    for (const raw of match[1].split(",")) {
      const selector = raw.replace(/\s+/g, " ").trim()
      if (selector) out.push({ selector, body })
    }
    match = pattern.exec(css)
  }
  return out
}

function tokenMap(body: string): Map<string, string> {
  const map = new Map<string, string>()
  for (const { prop, value } of declarations(body)) {
    if (prop.startsWith("--")) map.set(prop, value)
  }
  return map
}

function resolveVar(name: string, tokens: Map<string, string>, depth = 0): string {
  const value = tokens.get(name)
  if (value === undefined) return `<undeclared:${name}>`
  if (depth > 6) return `<cycle:${name}>`
  const ref = /^var\((--[\w-]+)\)$/.exec(value)
  if (!ref) return value
  return resolveVar(ref[1], tokens, depth + 1)
}

const sidebarTokensCss = readFileSync(
  resolve(HERE, "../../../src/shared/styles/tokens/sidebar.css"),
  "utf8",
)
const sidebarCss = sidebarTokensCss + "\n" + readFileSync(SIDEBAR_CSS, "utf8")
const tokensCss = readFileSync(TOKENS_CSS, "utf8")
const materialsCss = readFileSync(MATERIALS_CSS, "utf8")

const sidebarTokens = tokenMap(
  rulesOf(stripMedia(sidebarCss)).find((rule) => rule.selector === ".sidebar")?.body ?? "",
)
const materialTokens = tokenMap(
  rulesOf(materialsCss).find((rule) => rule.selector === ":root")?.body ?? "",
)
const rootTokens = new Map([
  ...materialTokens,
  ...tokenMap(rulesOf(tokensCss).find((rule) => rule.selector === ":root")?.body ?? ""),
])
const sidebarRules = rulesOf(stripMedia(sidebarCss)).filter((rule) => rule.selector !== ".sidebar")

const RETIRED = ["--app-font", "--app-font-brand", "--app-text-primary", "--app-text-secondary"]

const ROLES = [
  {
    selector: ".brand-title",
    size: "--sidebar-size-brand",
    px: 24,
    weight: "--sidebar-weight-brand",
    weightValue: 400,
  },
  {
    selector: ".sidebar__group-label",
    size: "--sidebar-size-group",
    px: 16,
    weight: "--sidebar-weight-group",
    weightValue: 400,
  },
  {
    selector: ".sidebar-menu__item",
    size: "--sidebar-size-nav",
    px: 18,
    weight: "--sidebar-weight-nav",
    weightValue: 500,
  },
  {
    selector: ".sidebar-menu__label",
    size: "--sidebar-size-nav",
    px: 18,
    weight: "--sidebar-weight-nav",
    weightValue: 500,
  },
  {
    selector: ".sidebar-menu__item--sub .sidebar-menu__label",
    size: "--sidebar-size-sub",
    px: 16,
    weight: "--sidebar-weight-item",
    weightValue: 700,
  },
  {
    selector: ".sidebar-menu__badge",
    size: "--sidebar-size-badge",
    px: 16,
    weight: "--sidebar-weight-item",
    weightValue: 700,
  },
  {
    selector: ".sidebar-menu__badge--dev",
    size: "--sidebar-size-badge",
    px: 16,
    weight: "--sidebar-weight-meta",
    weightValue: 600,
  },
  {
    selector: ".sidebar-menu__chevron",
    size: "--sidebar-size-mark",
    px: 20,
    weight: "--sidebar-weight-item",
    weightValue: 700,
  },
  {
    selector: ".sidebar__user-display",
    size: "--sidebar-size-user",
    px: 16,
    weight: "--sidebar-weight-footer",
    weightValue: 400,
  },
  {
    selector: ".sidebar__user-name",
    size: "--sidebar-size-user",
    px: 16,
    weight: "--sidebar-weight-footer",
    weightValue: 400,
  },
  {
    selector: ".sidebar__user-status",
    size: "--sidebar-size-meta",
    px: 16,
    weight: "--sidebar-weight-footer",
    weightValue: 400,
  },
  {
    selector: ".logout-btn",
    size: "--sidebar-size-meta",
    px: 16,
    weight: "--sidebar-weight-footer",
    weightValue: 400,
  },
  {
    selector: ".sidebar__icon-logout",
    size: "--sidebar-size-meta",
    px: 16,
    weight: "--sidebar-weight-footer",
    weightValue: 400,
  },
  {
    selector: ".sidebar__toggle",
    size: "--sidebar-size-meta",
    px: 16,
    weight: "--sidebar-weight-item-active",
    weightValue: 800,
  },
]

const FONT_TOKENS = ["--sidebar-font-brand", "--sidebar-font-ui"]

const ALLOWED_FONT_FAMILIES = ["var(--app-font)", "var(--app-font-brand)"]

const EXACT: [string, string][] = [
  ["--sidebar-lh-tight", "1.25"],
  ["--sidebar-lh-icon", "1"],
  ["--sidebar-lh-badge", "16px"],
  ["--sidebar-lh-badge-dev", "15px"],
  ["--sidebar-tracking-brand", "-0.02em"],
  ["--sidebar-tracking-none", "0"],
  ["--sidebar-tracking-group", "0.06em"],
  ["--sidebar-tracking-badge", "0.03em"],
]

describe("[P0] 侧栏排版令牌层", () => {
  it("`.sidebar` 声明了全部排版角色令牌", () => {
    const expected = [
      ...ROLES.flatMap((role) => [role.size, role.weight]),
      ...FONT_TOKENS,
      ...EXACT.map(([name]) => name),
      "--sidebar-color-text",
      "--sidebar-color-group",
      "--sidebar-color-status",
      "--sidebar-color-on-danger",
      "--sidebar-color-danger-text",
    ]
    expect([...new Set(expected)].filter((name) => !sidebarTokens.has(name))).toEqual([])
  })

  it("字号与字重令牌解析到登记的值（改值即改契约，需要同步用例）", () => {
    const merge = new Map([...rootTokens, ...sidebarTokens])
    const wrong: string[] = []
    for (const role of ROLES) {
      const px = resolveVar(role.size, merge)
      if (px !== `${role.px}px`) wrong.push(`${role.selector} ${role.size} → ${px}`)
      const weight = resolveVar(role.weight, merge)
      if (weight !== `${role.weightValue}`)
        wrong.push(`${role.selector} ${role.weight} → ${weight}`)
    }
    expect(wrong).toEqual([])
  })

  it("字族与颜色落在 T0 允许的族里", () => {
    const wrong: string[] = []
    for (const [name, value] of sidebarTokens) {
      if (name.startsWith("--sidebar-font-")) {
        if (!ALLOWED_FONT_FAMILIES.includes(value)) wrong.push(`${name} = ${value}`)
      }
      if (name.startsWith("--sidebar-color-")) {
        if (!/^var\(--app-(text|status|bg)-[\w-]+\)$/.test(value)) wrong.push(`${name} = ${value}`)
      }
    }
    expect(wrong).toEqual([])
  })

  it("固定行高与字距的登记值不变（徽标几何不漂移）", () => {
    const merge = new Map([...rootTokens, ...sidebarTokens])
    const wrong = EXACT.filter(([name, value]) => resolveVar(name, merge) !== value).map(
      ([name, value]) => `${name} 期望 ${value}，实际 ${resolveVar(name, merge)}`,
    )
    expect(wrong).toEqual([])
  })

  it("`.sidebar` 根规则以外不出现字面量，也不直取 T0", () => {
    const wrong: string[] = []
    for (const rule of sidebarRules) {
      for (const { prop, value } of declarations(rule.body)) {
        if (!TYPO_PROPS.has(prop)) continue
        if (!value.startsWith("var(--sidebar-")) wrong.push(`${rule.selector} ${prop}: ${value}`)
      }
    }
    expect(wrong).toEqual([])
  })

  it("侧栏排版声明不再引用退役的 T0 令牌", () => {
    const wrong: string[] = []
    for (const rule of sidebarRules) {
      for (const { prop, value } of declarations(rule.body)) {
        if (!TYPO_PROPS.has(prop)) continue
        const hit = RETIRED.find((name) => value.includes(`var(${name})`))
        if (hit) wrong.push(`${rule.selector} ${prop}: ${value}`)
      }
    }
    expect(wrong).toEqual([])
  })

  it("14 个文本落点各自显式声明登记的字号与字重", () => {
    const wrong: string[] = []
    for (const role of ROLES) {
      const rule = rulesOf(stripMedia(sidebarCss)).find(
        (candidate) => candidate.selector === role.selector,
      )
      if (!rule) {
        wrong.push(`${role.selector} 缺少独立规则`)
        continue
      }
      const map = new Map(declarations(rule.body).map((item) => [item.prop, item.value]))
      if (map.get("font-size") !== `var(${role.size})`) {
        wrong.push(
          `${role.selector} font-size 期望 var(${role.size})，实际 ${map.get("font-size")}`,
        )
      }
      if (map.get("font-weight") !== `var(${role.weight})`) {
        wrong.push(
          `${role.selector} font-weight 期望 var(${role.weight})，实际 ${map.get("font-weight")}`,
        )
      }
    }
    expect(wrong).toEqual([])
  })

  it("不存在悬空的 `--sidebar-*` 引用，也不在别处重复声明", () => {
    const referenced = [...sidebarCss.matchAll(/var\((--sidebar-[\w-]+)/g)].map((match) => match[1])
    expect([...new Set(referenced)].filter((name) => !sidebarTokens.has(name))).toEqual([])

    const stray: string[] = []
    for (const rule of sidebarRules) {
      for (const { prop } of declarations(rule.body)) {
        if (prop.startsWith("--sidebar-")) stray.push(`${rule.selector} ${prop}`)
      }
    }
    expect(stray).toEqual([])
  })
})
