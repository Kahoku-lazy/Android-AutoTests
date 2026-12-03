import { afterEach, describe, expect, it, vi } from "vitest"
import { mount } from "@vue/test-utils"
import { defineComponent, h } from "vue"
import {
  msUntilNextMidnight,
  useMidnightRefresh,
} from "@/modules/dashboard/composables/useMidnightRefresh"

function mountRollover(onRollover: () => void) {
  const Comp = defineComponent({
    setup() {
      useMidnightRefresh(onRollover)
      return () => h("div")
    },
  })
  return mount(Comp)
}

describe("[P1] useMidnightRefresh", () => {
  afterEach(() => {
    vi.useRealTimers()
  })

  it("距下一个零点：含 5 秒余量", () => {
    expect(msUntilNextMidnight(new Date(2026, 9, 21, 23, 59, 30))).toBe(30_000 + 5_000)
  })

  it("跨过本地零点：触发一次刷新", () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date(2026, 9, 21, 23, 59, 30))
    const onRollover = vi.fn()

    const wrapper = mountRollover(onRollover)
    expect(onRollover).not.toHaveBeenCalled()

    vi.advanceTimersByTime(36_000)

    expect(onRollover).toHaveBeenCalledTimes(1)
    wrapper.unmount()
  })

  it("卸载后：不再触发", () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date(2026, 9, 21, 23, 59, 30))
    const onRollover = vi.fn()

    const wrapper = mountRollover(onRollover)
    wrapper.unmount()
    vi.advanceTimersByTime(60_000)

    expect(onRollover).not.toHaveBeenCalled()
  })
})
