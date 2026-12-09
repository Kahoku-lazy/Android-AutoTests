import { describe, expect, it } from "vitest"
import { mount } from "@vue/test-utils"
import ControlPager from "@/shared/components/controls/ControlPager.vue"
import ControlSeg from "@/shared/components/controls/ControlSeg.vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import ControlSearch from "@/shared/components/controls/ControlSearch.vue"
import ControlSelect from "@/shared/components/controls/ControlSelect.vue"

const AppTooltipStub = { name: "AppTooltip", template: "<span><slot /></span>" }

function mountPager(props: { page: number; totalPages: number; count?: number }) {
  return mount(ControlPager, {
    props,
    global: { stubs: { AppTooltip: AppTooltipStub } },
  })
}

describe("[P0] ControlPager", () => {
  it("显示页码与总条数", () => {
    const wrapper = mountPager({ page: 2, totalPages: 3, count: 45 })
    expect(wrapper.find(".control-pager__info").text()).toContain("第 2 / 3 页")
    expect(wrapper.find(".control-pager__info").text()).toContain("共 45 条")
  })

  it("翻页键有可读名且按边界禁用", async () => {
    const wrapper = mountPager({ page: 1, totalPages: 3 })
    const buttons = wrapper.findAll("button")
    expect(buttons[0].attributes("aria-label")).toBe("上一页")
    expect(buttons[1].attributes("aria-label")).toBe("下一页")
    expect(buttons[0].attributes("disabled")).toBeDefined()
    await buttons[1].trigger("click")
    expect(wrapper.emitted("change")?.[0]).toEqual([2])
  })

  it("只有一页时两键都禁用且仍可见", () => {
    const wrapper = mountPager({ page: 1, totalPages: 1 })
    const buttons = wrapper.findAll("button")
    expect(buttons).toHaveLength(2)
    expect(buttons.every((b) => b.attributes("disabled") !== undefined)).toBe(true)
  })

  it("lead 插槽渲染在页码之前", () => {
    const wrapper = mount(ControlPager, {
      props: { page: 1, totalPages: 2 },
      slots: { lead: '<span class="lead">10</span>' },
      global: { stubs: { AppTooltip: AppTooltipStub } },
    })
    expect(wrapper.find(".lead").exists()).toBe(true)
  })
})

describe("[P0] ControlSeg", () => {
  const items = [
    { label: "10", value: 10 },
    { label: "20", value: 20 },
    { label: "50", value: 50 },
  ]

  it("选中项带 aria-pressed", () => {
    const wrapper = mount(ControlSeg, { props: { modelValue: 10, items } })
    const buttons = wrapper.findAll("button")
    expect(buttons[0].classes()).toContain("is-active")
    expect(buttons[0].attributes("aria-pressed")).toBe("true")
    expect(buttons[1].attributes("aria-pressed")).toBe("false")
  })

  it("点击未选项发出更新，点击选中项不发", async () => {
    const wrapper = mount(ControlSeg, { props: { modelValue: 10, items } })
    const buttons = wrapper.findAll("button")
    await buttons[2].trigger("click")
    expect(wrapper.emitted("update:modelValue")?.[0]).toEqual([50])
    await buttons[0].trigger("click")
    expect(wrapper.emitted("update:modelValue")).toHaveLength(1)
  })
})

describe("[P0] ControlChip", () => {
  it("默认 type / neutral 与文字", () => {
    const wrapper = mount(ControlChip, { props: { label: "需求拆解" } })
    expect(wrapper.classes()).toContain("control-chip--type")
    expect(wrapper.classes()).toContain("control-chip--neutral")
    expect(wrapper.text()).toContain("需求拆解")
  })

  it("type 形态映射 info / warning，且不渲染圆点", () => {
    const info = mount(ControlChip, { props: { label: "UI 自动化", variant: "type", tone: "info" } })
    expect(info.classes()).toContain("control-chip--type")
    expect(info.classes()).toContain("control-chip--info")
    const warning = mount(ControlChip, {
      props: { label: "P0", variant: "type", tone: "warning", dot: true },
    })
    expect(warning.classes()).toContain("control-chip--warning")
    expect(warning.find(".control-chip__dot").exists()).toBe(false)
  })

  it("status 形态映射 running / success / danger 与圆点", () => {
    const running = mount(ControlChip, {
      props: { label: "执行中", variant: "status", tone: "running", dot: true },
    })
    expect(running.classes()).toContain("control-chip--status")
    expect(running.classes()).toContain("control-chip--running")
    expect(running.find(".control-chip__dot").exists()).toBe(true)
    const success = mount(ControlChip, {
      props: { label: "通过", variant: "status", tone: "success" },
    })
    expect(success.classes()).toContain("control-chip--success")
    const danger = mount(ControlChip, {
      props: { label: "失败", variant: "status", tone: "danger" },
    })
    expect(danger.classes()).toContain("control-chip--danger")
  })

  it("插槽可覆盖 label", () => {
    const wrapper = mount(ControlChip, {
      props: { label: "x" },
      slots: { default: "自定义" },
    })
    expect(wrapper.text()).toContain("自定义")
  })
})

const ElInputStub = {
  name: "ElInput",
  props: ["modelValue", "placeholder", "clearable"],
  emits: ["update:modelValue"],
  template: '<div class="input-stub"><slot name="prefix" /></div>',
}

const ElSelectStub = {
  name: "ElSelect",
  props: ["modelValue", "placeholder", "clearable"],
  emits: ["update:modelValue"],
  template: '<div class="select-stub"><slot /></div>',
}

describe("[P0] ControlSearch", () => {
  it("宽度档与插槽透传", () => {
    const wrapper = mount(ControlSearch, {
      props: { modelValue: "", width: "sm" },
      slots: { prefix: '<span class="pre">⌕</span>' },
      global: { stubs: { "el-input": ElInputStub } },
    })
    expect(wrapper.classes()).toContain("control-search--sm")
    expect(wrapper.find(".pre").exists()).toBe(true)
  })

  it("输入与回车事件", async () => {
    const wrapper = mount(ControlSearch, {
      props: { modelValue: "" },
      global: { stubs: { "el-input": ElInputStub } },
    })
    wrapper.findComponent(ElInputStub).vm.$emit("update:modelValue", "abc")
    expect(wrapper.emitted("update:modelValue")?.[0]).toEqual(["abc"])
    await wrapper.find(".input-stub").trigger("keyup.enter")
    expect(wrapper.emitted("enter")?.[0]).toEqual([""])
  })
})

describe("[P0] ControlSelect", () => {
  it("选项渲染与更新事件", () => {
    const wrapper = mount(ControlSelect, {
      props: {
        modelValue: "all",
        width: "md",
        options: [
          { label: "全部", value: "all" },
          { label: "启用", value: "active" },
        ],
      },
      global: { stubs: { "el-select": ElSelectStub, "el-option": { template: "<span />" } } },
    })
    expect(wrapper.classes()).toContain("control-select--md")
    wrapper.findComponent(ElSelectStub).vm.$emit("update:modelValue", "active")
    expect(wrapper.emitted("update:modelValue")?.[0]).toEqual(["active"])
  })
})
