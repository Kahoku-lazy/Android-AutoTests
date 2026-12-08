import { execFileSync } from "node:child_process"
import { readFileSync, writeFileSync, unlinkSync, existsSync } from "node:fs"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"

const HERE = dirname(fileURLToPath(import.meta.url))
const FRONTEND = join(HERE, "..")
const SRC = join(FRONTEND, "src")
const FIXTURE = join(SRC, "__style-selftest.css")
const BASELINE = join(FRONTEND, "tests/style-literal-baseline.json")
const backup = readFileSync(BASELINE, "utf8")

let failed = 0

function runGate(extra = []) {
  try {
    const out = execFileSync("node", ["tests/check-style-gates.mjs", ...extra], {
      cwd: FRONTEND,
      encoding: "utf8",
      stdio: ["ignore", "pipe", "pipe"],
    })
    return { code: 0, out }
  } catch (error) {
    return { code: error.status ?? 1, out: `${error.stdout || ""}${error.stderr || ""}` }
  }
}

function expect(name, content, expectedCode, extraArgs = []) {
  writeFileSync(FIXTURE, content)
  const result = runGate(extraArgs)
  const ok = result.code === expectedCode
  if (!ok) failed++
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}（exit ${result.code}，期望 ${expectedCode}）`)
  if (!ok) console.log(result.out.split(/\r?\n/).slice(-6).join("\n"))
}

try {
  expect("混合 var+px 被计数", ".t { padding: var(--px-1) 7px; }", 1)
  expect("全零简写放行", ".t { margin: 0 auto; inset: 0 0 0 0; }", 0)
  expect("注释里的 px/色值不误报", "/* 12px #fff */ .t { padding: var(--px-1); }", 0)
  expect("多行自定义属性被扫描", ".t {\n  --x:\n    12px;\n}", 1)

  writeFileSync(FIXTURE, ".t { width: 7px; }")
  const before = JSON.parse(readFileSync(BASELINE, "utf8"))
  const clamp = runGate(["--update-baseline"])
  const after = JSON.parse(readFileSync(BASELINE, "utf8"))
  const total = (b) =>
    Object.values(b.files).reduce((s, f) => s + Object.values(f).reduce((n, v) => n + v, 0), 0)
  const ok = /拒绝抬高基线/.test(clamp.out) && total(after) === total(before)
  if (!ok) failed++
  console.log(`${ok ? "PASS" : "FAIL"}  基线只降不增（拒绝抬高）`)
  if (!ok) console.log(clamp.out.split(/\r?\n/).slice(-6).join("\n"))
} finally {
  if (existsSync(FIXTURE)) unlinkSync(FIXTURE)
  writeFileSync(BASELINE, backup)
}

console.log(failed === 0 ? "selftest 全部通过" : `selftest 失败 ${failed} 项`)
process.exit(failed === 0 ? 0 : 1)
