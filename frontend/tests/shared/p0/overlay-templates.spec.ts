import { describe, expect, it } from "vitest"
import { mount } from "@vue/test-utils"
import FormDialog from "@/shared/components/patterns/FormDialog.vue"
import NoticeDialog from "@/shared/components/patterns/NoticeDialog.vue"
import ConfirmDialog from "@/shared/components/patterns/ConfirmDialog.vue"
import DetailDrawer from "@/shared/components/patterns/DetailDrawer.vue"

const ElDialogStub = {
  name: "ElDialog",
  props: ["modelValue", "title", "width", "appendToBody", "destroyOnClose", "closeOnClickModal"],
  emits: ["update:modelValue"],
  template: `<section class="dlg" :data-width="width" :data-mask="String(closeOnClickModal)" :data-destroy="String(destroyOnClose)" :data-title="title"><div class="dlg-body"><slot /></div><footer class="dlg-foot"><slot name="footer" /></footer></section>`,
}

const ElDrawerStub = {
  name: "ElDrawer",
  props: ["modelValue", "title", "size", "appendToBody", "closeOnClickModal", "beforeClose"],
  emits: ["update:modelValue"],
  template: `<section class="drw" :data-size="size" :data-mask="String(closeOnClickModal)" :data-title="title"><div class="drw-body"><slot /></div><footer class="drw-foot"><slot name="footer" /></footer></section>`,
}

const stubs = { "el-dialog": ElDialogStub, "el-drawer": ElDrawerStub }

describe("[P0] 弹层模板", () => {
  it("FormDialog 窄表单宽度取 md 令牌，底部是取消 + 提交", () => {
    const wrapper = mount(FormDialog, {
      props: { modelValue: true, title: "新建助手", submitText: "创建" },
      global: { stubs },
    })
    expect(wrapper.find(".dlg").attributes("data-width")).toBe("var(--comp-dialog-width-md)")
    expect(wrapper.find(".dlg").attributes("data-mask")).toBe("false")
    expect(wrapper.find(".dlg").attributes("data-destroy")).toBe("true")
    const buttons = wrapper.findAll(".dlg-foot button")
    expect(buttons.map((b) => b.text())).toEqual(["取消", "创建"])
  })

  it("FormDialog 宽表单取 lg 令牌，提交中禁用并改文案", async () => {
    const wrapper = mount(FormDialog, {
      props: {
        modelValue: true,
        title: "新建任务",
        submitText: "开始运行",
        size: "wide",
        submitting: true,
      },
      global: { stubs },
    })
    expect(wrapper.find(".dlg").attributes("data-width")).toBe("var(--comp-dialog-width-lg)")
    const submit = wrapper.findAll(".dlg-foot button")[1]
    expect(submit.text()).toBe("提交中…")
    expect(submit.attributes("disabled")).toBeDefined()
  })

  it("FormDialog 取消与提交各自 emit", async () => {
    const wrapper = mount(FormDialog, {
      props: { modelValue: true, title: "新建助手", submitText: "创建" },
      global: { stubs },
    })
    const [cancel, submit] = wrapper.findAll(".dlg-foot button")
    await cancel.trigger("click")
    await submit.trigger("click")
    expect(wrapper.emitted("cancel")).toHaveLength(1)
    expect(wrapper.emitted("submit")).toHaveLength(1)
  })

  it("NoticeDialog 宽度取 sm 令牌，单按钮关闭", async () => {
    const wrapper = mount(NoticeDialog, {
      props: { modelValue: true, title: "提示" },
      global: { stubs },
    })
    expect(wrapper.find(".dlg").attributes("data-width")).toBe("var(--comp-dialog-width-sm)")
    const buttons = wrapper.findAll(".dlg-foot button")
    expect(buttons.map((b) => b.text())).toEqual(["关闭"])
    await buttons[0].trigger("click")
    expect(wrapper.emitted("close")).toHaveLength(1)
    expect(wrapper.emitted("update:modelValue")?.[0]).toEqual([false])
  })

  it("ConfirmDialog danger 渲染危险按钮，warning 渲染普通按钮", () => {
    const danger = mount(ConfirmDialog, {
      props: { modelValue: true, title: "删除设备", confirmText: "删除", severity: "danger" },
      global: { stubs },
    })
    expect(danger.findAll(".dlg-foot button")[1].classes()).toContain("control-key--danger")

    const warning = mount(ConfirmDialog, {
      props: { modelValue: true, title: "停用账号", confirmText: "确认", severity: "warning" },
      global: { stubs },
    })
    const classes = warning.findAll(".dlg-foot button")[1].classes()
    expect(classes).toContain("control-key")
    expect(classes).not.toContain("control-key--danger")
  })

  it("DetailDrawer 只读可点遮罩关闭，编辑态不关", () => {
    const read = mount(DetailDrawer, {
      props: { modelValue: true, title: "BUG 单详情" },
      global: { stubs },
    })
    expect(read.find(".drw").attributes("data-mask")).toBe("true")
    expect(read.find(".drw").attributes("data-size")).toBe("var(--comp-drawer-width-md)")

    const edit = mount(DetailDrawer, {
      props: { modelValue: true, title: "编辑模型", mode: "edit", size: "lg" },
      global: { stubs },
    })
    expect(edit.find(".drw").attributes("data-mask")).toBe("false")
    expect(edit.find(".drw").attributes("data-size")).toBe("var(--comp-drawer-width-lg)")
  })
})
