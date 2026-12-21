import { describe, expect, it } from "vitest"
import { guestRedirectTarget, signedInRedirectTarget } from "@/shared/auth/setup-gate"

describe("[P0] setup 路由守卫目标", () => {
  it("需要初始化：未登录时所有入口都去 /setup，已在 /setup 放行", () => {
    expect(guestRedirectTarget("/login", true)).toBe("/setup")
    expect(guestRedirectTarget("/dashboard", true)).toBe("/setup")
    expect(guestRedirectTarget("/", true)).toBe("/setup")
    expect(guestRedirectTarget("/setup", true)).toBe(true)
  })

  it("已初始化：/setup 回 /login，登录页放行，其它页面按旧口径回 /login", () => {
    expect(guestRedirectTarget("/setup", false)).toBe("/login")
    expect(guestRedirectTarget("/login", false)).toBe(true)
    expect(guestRedirectTarget("/dashboard", false)).toBe("/login")
    expect(guestRedirectTarget("/", false)).toBe("/login")
  })

  it("已登录：访问 /login 与 /setup 都回 /dashboard，其它页面放行", () => {
    expect(signedInRedirectTarget("/login")).toBe("/dashboard")
    expect(signedInRedirectTarget("/setup")).toBe("/dashboard")
    expect(signedInRedirectTarget("/dashboard")).toBe(true)
  })
})
