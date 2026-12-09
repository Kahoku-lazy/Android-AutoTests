import { describe, expect, it, vi } from "vitest"
import { mount } from "@vue/test-utils"
import SketchCard from "@/shared/components/SketchCard.vue"
import { sketchToneAt } from "@/shared/helpers/sketchCard"

describe("[P0] SketchCard", () => {
  it("tone cycle returns to the start", () => {
    expect(sketchToneAt(0)).toBe("var(--c-dashboard)")
    expect(sketchToneAt(1)).toBe("var(--c-device)")
    expect(sketchToneAt(8)).toBe(sketchToneAt(0))
  })

  it("renders title, empty description and meta", () => {
    const wrapper = mount(SketchCard, {
      props: { title: "制冰机回显", tone: "var(--c-case)", meta: "24 条 · 09-12" },
    })
    expect(wrapper.classes()).toContain("sketch-card")
    expect(wrapper.find(".sketch-card__title").text()).toBe("制冰机回显")
    expect(wrapper.find(".sketch-card__desc.is-muted").text()).toBe("暂无描述")
    expect(wrapper.find(".sketch-card__pg").text()).toBe("24 条 · 09-12")
    expect(wrapper.find(".sketch-card__kill").exists()).toBe(false)
  })

  it("click activates, delete does not bubble", async () => {
    const onActivate = vi.fn()
    const onDelete = vi.fn()
    const wrapper = mount(SketchCard, {
      props: { title: "可删", deletable: true },
      attrs: { onActivate, onDelete },
    })
    await wrapper.find(".sketch-card__kill").trigger("click")
    expect(onDelete).toHaveBeenCalledTimes(1)
    expect(onActivate).not.toHaveBeenCalled()
    await wrapper.trigger("click")
    expect(onActivate).toHaveBeenCalledTimes(1)
  })

  it("keyboard Enter activates", async () => {
    const onActivate = vi.fn()
    const wrapper = mount(SketchCard, {
      props: { title: "键盘" },
      attrs: { onActivate },
    })
    await wrapper.trigger("keydown", { key: "Enter" })
    expect(onActivate).toHaveBeenCalledTimes(1)
  })

  it("uses the default accent without seed", () => {
    const style = mount(SketchCard, { props: { title: "默认" } }).attributes("style") ?? ""
    expect(style).toContain("--sketch-accent: var(--c-dashboard)")
  })

  it("seed drives the accent", () => {
    const style = mount(SketchCard, { props: { title: "种子", seed: 1 } }).attributes("style") ?? ""
    expect(style).toContain("--sketch-accent: var(--c-device)")
  })

  it("explicit tone wins over seed", () => {
    const style =
      mount(SketchCard, {
        props: { title: "覆盖", seed: 1, tone: "var(--c-ops)" },
      }).attributes("style") ?? ""
    expect(style).toContain("--sketch-accent: var(--c-ops)")
  })
})
