import { existsSync, statSync } from "node:fs"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"

const FRONTEND = join(dirname(fileURLToPath(import.meta.url)), "..")
const FONT_DIR = join(FRONTEND, "public", "fonts", "harmonyos-sans")
const WEIGHTS = ["Regular", "Semibold", "Bold"]
const MIN_BYTES = 1_000_000
const MAX_BYTES = 6_000_000

const problems = []

for (const weight of WEIGHTS) {
  const file = join(FONT_DIR, `HarmonyOS_SansSC_${weight}.woff2`)
  if (!existsSync(file)) {
    problems.push(`缺失 HarmonyOS_SansSC_${weight}.woff2`)
    continue
  }
  const size = statSync(file).size
  if (size < MIN_BYTES || size > MAX_BYTES) {
    problems.push(`HarmonyOS_SansSC_${weight}.woff2 体积异常：${size} 字节`)
  }
}

if (problems.length > 0) {
  console.error("[check-fonts] 主字体资产不完整，构建中止：")
  for (const problem of problems) console.error(`  ${problem}`)
  console.error("  重建方式：python -m utils.fetch_fonts（需能访问华为官方发行包）")
  process.exit(1)
}

console.log(`[check-fonts] 通过：${WEIGHTS.length} 档鸿蒙 woff2 就位（${FONT_DIR}）`)
