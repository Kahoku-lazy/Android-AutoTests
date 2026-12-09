import { describe, expect, it } from "vitest"
import { mount } from "@vue/test-utils"
import FilterTabs from "@/shared/components/FilterTabs.vue"

const tabs = [
  { key: "all", label: "全部", count: 3 },
  { key: "sop", label: "SOP" },
]

describe("[P0] FilterTabs", () => {
  it("默认 variant 渲染胶囊页签与激活态", () => {
    const wrapper = mount(FilterTabs, { props: { tabs, modelValue: "all" } })
    expect(wrapper.classes()).toContain("filter-tabs--default")
    const buttons = wrapper.findAll("button")
    expect(buttons[0].classes()).toContain("active")
    expect(buttons[0].attributes("aria-pressed")).toBe("true")
    expect(buttons[0].text()).toContain("全部")
    expect(buttons[0].text()).toContain("3")
  })

  it("solid 与 boxed variant 输出对应修饰类", () => {
    const solid = mount(FilterTabs, {
      props: { tabs, modelValue: "all", variant: "solid" },
    })
    expect(solid.classes()).toContain("filter-tabs--solid")
    const boxed = mount(FilterTabs, {
      props: { tabs, modelValue: "all", variant: "boxed", accent: "var(--c-case)" },
    })
    expect(boxed.classes()).toContain("filter-tabs--boxed")
    expect(boxed.attributes("style")).toContain("--tabs-accent")
    expect(boxed.attributes("style")).toContain("var(--c-case)")
  })

  it("点击页签派发 update:modelValue", async () => {
    const wrapper = mount(FilterTabs, { props: { tabs, modelValue: "all" } })
    await wrapper.findAll("button")[1].trigger("click")
    expect(wrapper.emitted("update:modelValue")?.[0]).toEqual(["sop"])
  })

  it("semantics=tabs 输出 tablist/tab 语义与键盘切换", async () => {
    const panelTabs = [
      { key: "query", label: "提问", panelId: "panel-query" },
      { key: "eval", label: "评测", panelId: "panel-eval" },
    ]
    const wrapper = mount(FilterTabs, {
      props: { tabs: panelTabs, modelValue: "query", semantics: "tabs" },
    })
    expect(wrapper.attributes("role")).toBe("tablist")
    const buttons = wrapper.findAll("button")
    expect(buttons[0].attributes("role")).toBe("tab")
    expect(buttons[0].attributes("aria-selected")).toBe("true")
    expect(buttons[0].attributes("aria-controls")).toBe("panel-query")
    expect(buttons[0].attributes("tabindex")).toBe("0")
    expect(buttons[1].attributes("tabindex")).toBe("-1")
    await buttons[0].trigger("keydown", { key: "ArrowRight" })
    expect(wrapper.emitted("update:modelValue")?.[0]).toEqual(["eval"])
  })
})
