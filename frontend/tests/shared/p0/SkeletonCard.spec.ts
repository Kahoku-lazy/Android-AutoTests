// @ts-nocheck — 本文件用 node:fs 读源码校验主题契约，不纳入浏览器 DOM 类型
import { readFileSync } from "node:fs"
import { dirname, resolve } from "node:path"
import { fileURLToPath } from "node:url"
import { describe, expect, it } from "vitest"

const HERE = dirname(fileURLToPath(import.meta.url))
const TOKENS = readFileSync(resolve(HERE, "../../../src/shared/styles/tokens.css"), "utf8")
const SKELETON = readFileSync(
  resolve(HERE, "../../../src/shared/components/patterns/SkeletonCard.vue"),
  "utf8",
)

function declaredValue(name: string): string | undefined {
  const match = new RegExp(`${name}\\s*:\\s*([^;]+);`).exec(TOKENS)
  return match?.[1].trim()
}

function resolveToken(name: string, depth = 0): string {
  const value = declaredValue(name)
  if (value === undefined) return `<undeclared:${name}>`
  if (depth > 4) return `<cycle:${name}>`
  const ref = /^var\((--[\w-]+)\)$/.exec(value)
  return ref ? resolveToken(ref[1], depth + 1) : value
}

describe("[P0] 加载骨架主题契约", () => {
  it("shimmer 两级灰必须解析到不同值（同值会退化成静止灰块）", () => {
    const faint = resolveToken("--comp-skeleton-shimmer-faint")
    const base = resolveToken("--comp-skeleton-shimmer-base")
    expect(faint).not.toMatch(/^</)
    expect(base).not.toMatch(/^</)
    expect(faint).not.toBe(base)
  })

  it("容器按卡片规格带 1px 墨 10% 描边与不对称圆角", () => {
    expect(SKELETON).toMatch(
      /border:\s*1px solid color-mix\(in srgb, var\(--ink\) 10%, transparent\);/,
    )
    expect(SKELETON).toMatch(/border-radius:\s*var\(--app-radius-md\);/)
  })

  it("减动效下关闭 shimmer", () => {
    expect(SKELETON).toContain("prefers-reduced-motion: reduce")
    expect(SKELETON).toMatch(/animation:\s*none;/)
  })
})
