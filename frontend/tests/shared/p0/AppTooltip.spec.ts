import { describe, expect, it } from "vitest"
import { mount } from "@vue/test-utils"
import AppTooltip from "@/shared/components/AppTooltip.vue"

const ElTooltipStub = {
  name: "ElTooltip",
  props: ["content", "placement", "disabled", "offset", "effect", "popperClass"],
  template: `<div class="tip-stub" :data-content="content" :data-placement="placement" :data-disabled="String(disabled)" :data-offset="String(offset)"><slot /></div>`,
}

describe("[P0] AppTooltip", () => {
  it("透传 content / placement / offset，默认 top + 6px", () => {
    const wrapper = mount(AppTooltip, {
      props: { content: "占用者：ops-zhang" },
      slots: { default: '<span class="ref">执行中</span>' },
      global: { stubs: { "el-tooltip": ElTooltipStub } },
    })
    const stub = wrapper.find(".tip-stub")
    expect(stub.attributes("data-content")).toBe("占用者：ops-zhang")
    expect(stub.attributes("data-placement")).toBe("top")
    expect(stub.attributes("data-offset")).toBe("6")
    expect(wrapper.find(".ref").exists()).toBe(true)
  })

  it("disabled 与 placement 透传", () => {
    const wrapper = mount(AppTooltip, {
      props: { content: "x", disabled: true, placement: "bottom" },
      slots: { default: "<span />" },
      global: { stubs: { "el-tooltip": ElTooltipStub } },
    })
    const stub = wrapper.find(".tip-stub")
    expect(stub.attributes("data-disabled")).toBe("true")
    expect(stub.attributes("data-placement")).toBe("bottom")
  })
})
