import { execFileSync } from "node:child_process"
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"

const FRONTEND = join(dirname(fileURLToPath(import.meta.url)), "..")
const MARKER = "# font-rules-gate"
const root = execFileSync("git", ["-C", FRONTEND, "rev-parse", "--show-toplevel"], { encoding: "utf8" }).trim()
const hooksDir = join(root, ".git", "hooks")
const target = join(hooksDir, "pre-commit")
const script = `#!/bin/sh
${MARKER}
node "${join(FRONTEND, "tests", "check-font-rules.mjs").replace(/\\/g, "/")}" --staged || exit 1
`

mkdirSync(hooksDir, { recursive: true })

if (existsSync(target)) {
  const current = readFileSync(target, "utf8")
  if (!current.includes(MARKER)) {
    console.error(`[hooks] ${target} 已存在且不是本门禁写入的，未覆盖。请手工在末尾追加：`)
    console.error(script)
    process.exit(1)
  }
}

writeFileSync(target, script, { encoding: "utf8", mode: 0o755 })
console.log(`[hooks] 已写入 ${target}（git commit 时跑 check-font-rules.mjs --staged）`)
