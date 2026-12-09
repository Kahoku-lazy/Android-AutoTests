import { describe, expect, it, vi } from "vitest"
import { mount } from "@vue/test-utils"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"

describe("[P0] DoodleBtn", () => {
  it("默认普通 tone 使用 control-key", () => {
    const wrapper = mount(DoodleBtn, { slots: { default: "操作" } })
    expect(wrapper.classes()).toContain("control-key")
    expect(wrapper.classes()).not.toContain("control-key--danger")
    expect(wrapper.text()).toBe("操作")
  })

  it("danger tone 映射危险类", () => {
    const wrapper = mount(DoodleBtn, {
      props: { tone: "danger" },
      slots: { default: "删除" },
    })
    expect(wrapper.classes()).toContain("control-key")
    expect(wrapper.classes()).toContain("control-key--danger")
  })

  it("点击触发 click", async () => {
    const onClick = vi.fn()
    const wrapper = mount(DoodleBtn, {
      attrs: { onClick },
      slots: { default: "校验" },
    })
    await wrapper.trigger("click")
    expect(onClick).toHaveBeenCalledTimes(1)
  })

  it("disabled 时不可点", async () => {
    const onClick = vi.fn()
    const wrapper = mount(DoodleBtn, {
      props: { disabled: true },
      attrs: { onClick },
      slots: { default: "删除" },
    })
    expect(wrapper.attributes("disabled")).toBeDefined()
    await wrapper.trigger("click")
    expect(onClick).not.toHaveBeenCalled()
  })

  it("loading 时不可点", async () => {
    const onClick = vi.fn()
    const wrapper = mount(DoodleBtn, {
      props: { loading: true },
      attrs: { onClick },
      slots: { default: "提交" },
    })
    expect(wrapper.classes()).toContain("is-loading")
    await wrapper.trigger("click")
    expect(onClick).not.toHaveBeenCalled()
  })
})
