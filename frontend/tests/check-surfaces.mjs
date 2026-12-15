import { mkdirSync, readFileSync, writeFileSync } from "node:fs"
import { fileURLToPath } from "node:url"
import { chromium } from "playwright"

const BASE = process.env.SURFACES_BASE ?? "http://127.0.0.1:5173"
const PROJECT_ID = process.env.SURFACES_PROJECT_ID ?? "26"
const MIN_COMPOSER_INPUT_WIDTH = 360
const ROW_SELECTOR = ".ac-table tbody tr, .el-table__body tr"
const DATA_TIMEOUT = 5000
const CHROMIUM = process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE
const USER = process.env.SURFACES_USER
const PASSWORD = process.env.SURFACES_PASSWORD
if (!USER || !PASSWORD) {
  throw new Error("SURFACES_USER and SURFACES_PASSWORD are required")
}
const ROOT = fileURLToPath(new URL("../..", import.meta.url))
const OUT = `${ROOT}/temps/surfaces`
mkdirSync(OUT, { recursive: true })

const manifest = JSON.parse(
  readFileSync(new URL("./surfaces.manifest.json", import.meta.url), "utf-8"),
)
const failures = []
const entries = []
const dataSkips = []

function skippedCount() {
  return manifest.subpages.filter((s) => s.skip).length + dataSkips.length
}

function resolveRoute(route) {
  return route.replace("{{projectId}}", PROJECT_ID)
}

const browser = await chromium.launch(CHROMIUM ? { executablePath: CHROMIUM } : {})

async function run() {
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } })
  const login = await context.request.post(`${BASE}/api/auth/login/`, {
    data: { username: USER, password: PASSWORD },
  })
  if (!login.ok()) throw new Error(`login failed: ${login.status()}`)
  const auth = await login.json()
  const access = auth?.data?.access_token
  const refresh = auth?.data?.refresh_token
  if (!access || !refresh) throw new Error("login response missing access_token/refresh_token")
  await context.addInitScript(
    ([accessToken, refreshToken]) => {
      localStorage.setItem("access_token", accessToken)
      localStorage.setItem("refresh_token", refreshToken)
    },
    [access, refresh],
  )
  const page = await context.newPage()

  async function gotoRoute(route) {
    const path = resolveRoute(route)
    await page.goto(BASE + path, { waitUntil: "domcontentloaded", timeout: 30000 })
    await page.locator(".app-shell").waitFor({ state: "visible", timeout: 10000 })
    const expectedUrl = new URL(BASE + path)
    const actualUrl = new URL(page.url())
    if (actualUrl.pathname !== expectedUrl.pathname || actualUrl.search !== expectedUrl.search) {
      throw new Error(`redirected to ${actualUrl.pathname}${actualUrl.search}`)
    }
  }

async function click(action) {
  if (!action) return
  if (action.type === "row") {
    await page.locator(ROW_SELECTOR).first().click({ timeout: 5000 })
    return
  }
  if (action.type === "button") {
    const exact = page.getByRole("button", { name: action.name, exact: true })
    if ((await exact.count()) > 0) {
      await exact.first().click({ timeout: 5000 })
      return
    }
    const button = page.getByRole("button", { name: action.name })
    if ((await button.count()) > 0) {
      await button.first().click({ timeout: 5000 })
      return
    }
    const tab = page.getByRole("tab", { name: action.name })
    if ((await tab.count()) > 0) {
      await tab.first().click({ timeout: 5000 })
      return
    }
    const clickable = page
      .locator("a, button, [role='button'], [role='tab'], .filter-tab")
      .filter({ hasText: action.name })
      .first()
    if (!(await clickable.count())) throw new Error(`no clickable target: ${action.name}`)
    await clickable.click({ timeout: 5000 })
    return
  }
  if (action.type === "selector") {
    await page.locator(action.selector).first().click({ timeout: 5000 })
    return
  }
  if (action.type === "aria") {
    await page.getByLabel(action.name).first().click({ timeout: 5000 })
    return
  }
  if (action.type === "select") {
    await page.locator(action.selector).first().click({ timeout: 5000 })
    await page.locator(".el-select-dropdown__item:visible").first().click({ timeout: 5000 })
    return
  }
  throw new Error(`unknown action: ${action.type}`)
}

async function assertExpectation(expect, action) {
  if (!expect) return
  const selectors = {
    dialog: ".el-dialog",
    drawer: ".el-drawer",
    tab: "[role='tab'][aria-selected='true'], .filter-tab.active",
    viewer: ".rv-tabs",
  }
  if (expect === "page") return
  const selector = selectors[expect]
  if (!selector) throw new Error(`unknown expectation: ${expect}`)
  const active = page.locator(`:is(${selector}):visible`).first()
  try {
    await active.waitFor({ state: "visible", timeout: 3000 })
  } catch {
    throw new Error(`expected ${expect} did not open`)
  }
  if (expect === "tab" && action?.name) {
    const label = (await active.textContent()) ?? ""
    if (!label.includes(action.name)) {
      throw new Error(`expected tab ${action.name}, got ${label.trim()}`)
    }
  }
}

async function audit(id, label) {
  const data = await page.evaluate(() => {
    const visible = (el) => {
      const s = getComputedStyle(el)
      const r = el.getBoundingClientRect()
      return (
        s.display !== "none" &&
        s.visibility !== "hidden" &&
        Number(s.opacity) > 0.05 &&
        r.width > 1 &&
        r.height > 1
      )
    }
    const parse = (value) => {
      const srgb = value?.match(
        /color\(srgb\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)(?:\s*\/\s*([\d.]+))?\)/,
      )
      if (srgb) {
        return { r: +srgb[1] * 255, g: +srgb[2] * 255, b: +srgb[3] * 255, a: +(srgb[4] ?? "1") }
      }
      const m = value?.match(/rgba?\(([^)]+)\)/)
      if (!m) return null
      const [r, g, b, a = "1"] = m[1].split(/[,\s/]+/).filter(Boolean)
      return { r: +r, g: +g, b: +b, a: +a }
    }
    const toHsl = ({ r, g, b }) => {
      const rr = r / 255
      const gg = g / 255
      const bb = b / 255
      const max = Math.max(rr, gg, bb)
      const min = Math.min(rr, gg, bb)
      const l = (max + min) / 2
      const d = max - min
      if (d === 0) return { h: 0, s: 0, l }
      const s = d / (1 - Math.abs(2 * l - 1))
      let h
      if (max === rr) h = ((gg - bb) / d) % 6
      else if (max === gg) h = (bb - rr) / d + 2
      else h = (rr - gg) / d + 4
      h = (h * 60 + 360) % 360
      return { h, s, l }
    }
    const paper = []
    const paperExempt = [
      "sketch-card__icon",
      "kpi-card__icon",
      "d-card__icon",
      "assistant-ava",
      "control-chip",
      "lk-badge",
      "lp-badge",
    ]
    for (const el of document.querySelectorAll("body *")) {
      if (!visible(el)) continue
      const cls = typeof el.className === "string" ? el.className : ""
      if (paperExempt.some((name) => cls.includes(name))) continue
      const s = getComputedStyle(el)
      const c = parse(s.backgroundColor)
      if (!c || c.a < 0.5) continue
      const hsl = toHsl(c)
      const r = el.getBoundingClientRect()
      if (
        hsl.h >= 15 &&
        hsl.h <= 75 &&
        hsl.s >= 0.08 &&
        hsl.l >= 0.55 &&
        r.width * r.height >= 500
      ) {
        paper.push({
          tag: el.tagName.toLowerCase(),
          cls: typeof el.className === "string" ? el.className.slice(0, 80) : "",
          area: Math.round(r.width * r.height),
          color: s.backgroundColor,
          h: Math.round(hsl.h),
          s: Math.round(hsl.s * 100),
          l: Math.round(hsl.l * 100),
        })
      }
    }
    const allowed = new Set([14, 16, 18, 20, 24, 32, 42, 48, 96])
    const fonts = []
    for (const el of document.querySelectorAll("body *")) {
      if (!visible(el)) continue
      const own = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())
      if (!own) continue
      const size = Math.round(parseFloat(getComputedStyle(el).fontSize))
      if (!allowed.has(size)) {
        fonts.push({
          tag: el.tagName.toLowerCase(),
          cls: typeof el.className === "string" ? el.className.slice(0, 80) : "",
          size,
          text: (el.textContent || "").trim().slice(0, 40),
        })
      }
    }
    const headers = []
    for (const th of document.querySelectorAll("th")) {
      if (!visible(th)) continue
      const s = getComputedStyle(th)
      if (parseFloat(s.letterSpacing) > 0.1 || s.textTransform === "uppercase") {
        headers.push({
          text: (th.textContent || "").trim().slice(0, 30),
          spacing: s.letterSpacing,
          transform: s.textTransform,
        })
      }
    }
    const inputs = []
    for (const wrap of document.querySelectorAll(
      ".el-input__wrapper, .el-select__wrapper, .el-textarea__inner",
    )) {
      if (!visible(wrap)) continue
      if (
        wrap.matches("input:disabled, textarea:disabled") ||
        wrap.closest(".is-disabled") ||
        wrap.querySelector("input:disabled, textarea:disabled")
      ) {
        continue
      }
      const s = getComputedStyle(wrap)
      const c = parse(s.backgroundColor)
      if (!c || c.r < 245 || c.g < 245 || c.b < 245) {
        inputs.push({
          tag: wrap.tagName.toLowerCase(),
          cls: typeof wrap.className === "string" ? wrap.className.slice(0, 80) : "",
          bg: s.backgroundColor,
          border: s.borderTopColor,
        })
        continue
      }
      if (parseFloat(s.borderTopWidth) > 0 && s.borderTopStyle !== "none") {
        const border = parse(s.borderTopColor)
        if (border && border.b <= border.r + 20 && !s.boxShadow.includes("inset")) {
          inputs.push({
            tag: wrap.tagName.toLowerCase(),
            cls: typeof wrap.className === "string" ? wrap.className.slice(0, 80) : "",
            bg: s.backgroundColor,
            border: s.borderTopColor,
          })
        }
      }
    }
    const overlays = []
    for (const el of document.querySelectorAll(".el-dialog, .el-drawer")) {
      if (!visible(el)) continue
      const s = getComputedStyle(el)
      const c = parse(s.backgroundColor)
      if (!c || c.r < 245 || c.g < 245 || c.b < 245) {
        overlays.push({ cls: el.className.slice(0, 80), bg: s.backgroundColor })
      }
    }
    const box = (selector) => {
      const el = document.querySelector(selector)
      if (!el) return null
      const r = el.getBoundingClientRect()
      if (r.width <= 1 || r.height <= 1) return null
      return Math.round(r.width)
    }
    const layout = {
      composer: box(".session-composer"),
      chat: box(".chat-composer"),
      input: box(".chat-composer__input"),
    }
    return { paper, fonts, headers, inputs, overlays, layout }
  })
  const issues = []
  if (data.paper.length) issues.push(`paper ${data.paper.length}`)
  if (data.fonts.length) issues.push(`font ${data.fonts.length}`)
  if (data.headers.length) issues.push(`header ${data.headers.length}`)
  if (data.inputs.length) issues.push(`input ${data.inputs.length}`)
  if (data.overlays.length) issues.push(`overlay ${data.overlays.length}`)
  if (data.layout.composer !== null && data.layout.input !== null && data.layout.input < MIN_COMPOSER_INPUT_WIDTH) {
    issues.push(`composer ${data.layout.input}`)
  }
  entries.push({ id, label, ...data, issues })
  if (issues.length) failures.push({ id, label, issues })
  await page.screenshot({ path: `${OUT}/${id}.png` })
}

function assertCounts() {
  const expected = manifest.expectedCounts ?? {}
  if (expected.routes !== undefined && manifest.routes.length !== expected.routes) {
    failures.push({
      id: "manifest",
      label: "routes",
      issues: [`expected ${expected.routes}, got ${manifest.routes.length}`],
    })
  }
  if (expected.subpages !== undefined && manifest.subpages.length !== expected.subpages) {
    failures.push({
      id: "manifest",
      label: "subpages",
      issues: [`expected ${expected.subpages}, got ${manifest.subpages.length}`],
    })
  }
}
assertCounts()

function dataTarget(open) {
  if (open?.type === "selector") return page.locator(open.selector)
  if (open?.type === "row") return page.locator(ROW_SELECTOR)
  return null
}

async function skipWhenNoData(item) {
  if (!item.requiresData) return false
  const target = dataTarget(item.open)
  if (!target) return false
  await page
    .waitForFunction(
      () =>
        ![...document.querySelectorAll(".el-loading-mask")].some((el) => {
          const style = getComputedStyle(el)
          const rect = el.getBoundingClientRect()
          return (
            style.display !== "none" &&
            style.visibility !== "hidden" &&
            rect.width > 1 &&
            rect.height > 1
          )
        }),
      { timeout: DATA_TIMEOUT },
    )
    .catch(() => null)
  try {
    await target.first().waitFor({ state: "attached", timeout: DATA_TIMEOUT })
    return false
  } catch {
    const empty = page.locator(".empty-state:visible, .el-table__empty-text:visible")
    if (await empty.count()) {
      dataSkips.push({ id: item.id, route: item.route, reason: "无数据" })
      return true
    }
    throw new Error("数据在等待窗口内未出现，页面也没有可读空态")
  }
}

for (const item of manifest.routes) {
  try {
    await gotoRoute(item.route)
    await page.waitForTimeout(900)
    if (await skipWhenNoData(item)) continue
    await click(item.open)
    await page.waitForTimeout(700)
    await assertExpectation(item.expect, item.open)
    await audit(item.id, item.route)
  } catch (error) {
    failures.push({ id: item.id, label: item.route, issues: [`action: ${error.message}`] })
  }
}

for (const item of manifest.subpages) {
  if (item.skip) continue
  try {
    await gotoRoute(item.route)
    await page.waitForTimeout(900)
    if (await skipWhenNoData(item)) continue
    await click(item.open)
    await page.waitForTimeout(700)
    await click(item.then)
    await page.waitForTimeout(700)
    await assertExpectation(item.expect, item.then ?? item.open)
    await audit(item.id, `${item.route} ${item.id}`)
  } catch (error) {
    failures.push({ id: item.id, label: item.route, issues: [`action: ${error.message}`] })
  }
}

for (const exception of manifest.exceptions) {
  const anon = await browser.newContext({ viewport: { width: 1440, height: 900 } })
  try {
    const anonPage = await anon.newPage()
    await anonPage.goto(BASE + exception.route, { waitUntil: "networkidle", timeout: 30000 })
    await anonPage.waitForTimeout(900)
    const name = exception.route === "/login" ? "login" : exception.route.replace(/\W+/g, "-")
    await anonPage.screenshot({ path: `${OUT}/${name}.png` })
  } catch (error) {
    failures.push({
      id: exception.route,
      label: exception.route,
      issues: [`navigation: ${error.message}`],
    })
  } finally {
    await anon.close()
  }
}

writeFileSync(
  `${OUT}/report.json`,
  JSON.stringify(
    {
      generatedAt: new Date().toISOString(),
      base: BASE,
      counts: {
        routes: manifest.routes.length,
        subpages: manifest.subpages.length,
        executed: entries.length,
        skipped: skippedCount(),
        dataSkipped: dataSkips,
      },
      failures,
      entries,
    },
    null,
    2,
  ),
  "utf-8",
)
}

try {
  await run()
} finally {
  await browser.close()
}

console.log(
  `[surfaces] routes ${manifest.routes.length} / subpages ${manifest.subpages.length} / executed ${entries.length} / skipped ${skippedCount()}`,
)
for (const skipped of dataSkips) {
  console.log(`[surfaces] SKIP ${skipped.id} (${skipped.route}): ${skipped.reason}`)
}
for (const entry of entries) {
  if (entry.paper.length) {
    const top = entry.paper.sort((a, b) => b.area - a.area)[0]
    console.error(
      `[surfaces] paper ${entry.id}: ${entry.paper.length} 处，最大 ${top.cls || top.tag} ${top.color} ${top.area}px²`,
    )
  }
}
if (failures.length) {
  for (const failure of failures) {
    console.error(`[surfaces] FAIL ${failure.id} (${failure.label}): ${failure.issues.join(", ")}`)
  }
  process.exitCode = 1
} else {
  console.log("[surfaces] PASS")
}
