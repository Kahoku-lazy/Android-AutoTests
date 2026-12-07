import type { Router } from "vue-router"
import type { OverlayCloseReason } from "@/shared/components/patterns/overlay-close"

export interface OverlayHandle {
  id: string
  template: string
}

interface OverlayEntry extends OverlayHandle {
  module: string
  openedAt: number
  closing: boolean
}

export interface OverlayGuard {
  open(handle: OverlayHandle): void
  close(id: string, reason?: OverlayCloseReason): void
  snapshot(): OverlayEntry[]
}

export interface OverlayGuardOptions {
  warn?: (message: string) => void
  now?: () => number
  delay?: number
  router?: Router
  getModule?: () => string
  hasElement?: (id: string) => boolean
}

declare global {
  interface Window {
    __overlayGuard?: OverlayGuard
  }
}

const DEFAULT_DELAY = 400

function defaultGetModule(): string {
  return typeof location === "undefined" ? "unknown" : location.pathname
}

function defaultHasElement(id: string): boolean {
  if (typeof document === "undefined") return true
  return Boolean(document.querySelector('[data-overlay-id="' + id + '"]'))
}

export function createOverlayGuard(options: OverlayGuardOptions = {}): OverlayGuard {
  const warn = options.warn ?? ((message: string) => console.warn(message))
  const now = options.now ?? (() => Date.now())
  const getModule = options.getModule ?? defaultGetModule
  const entries = new Map<string, OverlayEntry>()
  const reported = new Set<string>()

  const report = (key: string, message: string) => {
    if (reported.has(key)) return
    reported.add(key)
    warn("[overlay-guard] " + message)
  }

  return {
    open(handle) {
      if (entries.has(handle.id)) return
      const blocking = Array.from(entries.values()).filter((entry) => !entry.closing)
      if (blocking.length > 0) {
        report(
          "stack:" + handle.id,
          "同时打开了 " +
            (blocking.length + 1) +
            " 个阻塞层：" +
            blocking.map((entry) => entry.template + "@" + entry.module).join("、") +
            "，新开的是 " +
            handle.template +
            "；阻塞层应当串行，确认上一个已经关闭。",
        )
      }
      entries.set(handle.id, {
        ...handle,
        module: getModule(),
        openedAt: now(),
        closing: false,
      })
    },

    close(id, reason) {
      const entry = entries.get(id)
      if (!entry) return
      if (!reason) {
        report(
          "reason:" + id,
          entry.template + " 关闭时没有带上关闭原因；四条路径必须都走 requestClose(reason)。",
        )
      }
      entry.closing = true
      entries.delete(id)
    },

    snapshot() {
      return Array.from(entries.values())
    },
  }
}

export function installOverlayGuard(options: OverlayGuardOptions = {}): OverlayGuard {
  const guard = createOverlayGuard(options)
  if (!import.meta.env.DEV || typeof window === "undefined") return guard

  window.__overlayGuard = guard

  const delay = options.delay ?? DEFAULT_DELAY
  const hasElement = options.hasElement ?? defaultHasElement
  const warn = options.warn ?? ((message: string) => console.warn(message))

  const sweep = () => {
    for (const entry of guard.snapshot()) {
      if (!hasElement(entry.id)) {
        warn(
          "[overlay-guard] " +
            entry.template +
            " 已经关闭 " +
            delay +
            "ms 以上却没有注销登记（" +
            entry.module +
            "）；关闭路径漏了 requestClose。",
        )
        guard.close(entry.id, "programmatic")
      }
    }
  }

  const timer = setInterval(sweep, delay)

  if (options.router) {
    options.router.afterEach(() => {
      const leftovers = guard.snapshot()
      if (leftovers.length === 0) return
      warn(
        "[overlay-guard] 路由已切换但仍有 " +
          leftovers.length +
          " 个阻塞层未关：" +
          leftovers.map((entry) => entry.template + "@" + entry.module).join("、") +
          "；路由变化应当由 router.afterEach 统一关闭。",
      )
    })
  }

  if (typeof window !== "undefined") {
    window.addEventListener("beforeunload", () => clearInterval(timer), { once: true })
  }

  return guard
}
