import { afterEach, describe, expect, it } from "vitest"
import { enableAutoUnmount, mount } from "@vue/test-utils"
import FormDialog from "@/shared/components/patterns/FormDialog.vue"
import NoticeDialog from "@/shared/components/patterns/NoticeDialog.vue"
import ConfirmDialog from "@/shared/components/patterns/ConfirmDialog.vue"
import DetailDrawer from "@/shared/components/patterns/DetailDrawer.vue"
import { closeAllOverlays, openOverlayCount } from "@/shared/composables/overlay-stack"

const ElDialogStub = {
  name: "ElDialog",
  props: ["modelValue", "title", "width", "appendToBody", "destroyOnClose", "closeOnClickModal"],
  emits: ["update:modelValue"],
  template: `<section class="dlg"><div class="dlg-body"><slot /></div><footer class="dlg-foot"><slot name="footer" /></footer></section>`,
}

const ElDrawerStub = {
  name: "ElDrawer",
  props: ["modelValue", "title", "size", "appendToBody", "closeOnClickModal", "beforeClose"],
  emits: ["update:modelValue"],
  template: `<section class="drw"><div class="drw-body"><slot /></div><footer class="drw-foot"><slot name="footer" /></footer></section>`,
}

const stubs = { "el-dialog": ElDialogStub, "el-drawer": ElDrawerStub }

enableAutoUnmount(afterEach)

function reasons(wrapper: ReturnType<typeof mount>): string[] {
  return (wrapper.emitted("close-request") ?? []).map((args) => String(args[0]))
}

describe("[P0] 关闭契约", () => {
  it("FormDialog 取消走 action，遮罩/ESC 走 dismiss", async () => {
    const wrapper = mount(FormDialog, {
      props: { modelValue: true, title: "新建助手", submitText: "创建" },
      global: { stubs },
    })
    await wrapper.findAll(".dlg-foot button")[0].trigger("click")
    expect(reasons(wrapper)).toEqual(["action"])
    expect(wrapper.emitted("cancel")).toHaveLength(1)

    await wrapper.findComponent(ElDialogStub).vm.$emit("update:modelValue", false)
    const updates = wrapper.emitted("update:modelValue") ?? []
    expect(reasons(wrapper)).toEqual(["action", "dismiss"])
    expect(updates[updates.length - 1]).toEqual([false])
  })

  it("NoticeDialog 关闭按钮与 dismiss 都带原因", async () => {
    const wrapper = mount(NoticeDialog, {
      props: { modelValue: true, title: "提示" },
      global: { stubs },
    })
    await wrapper.find(".dlg-foot button").trigger("click")
    await wrapper.findComponent(ElDialogStub).vm.$emit("update:modelValue", false)
    expect(reasons(wrapper)).toEqual(["action", "dismiss"])
  })

  it("ConfirmDialog 取消是 action，不把 dismiss 当取消", async () => {
    const wrapper = mount(ConfirmDialog, {
      props: { modelValue: true, title: "删除", confirmText: "删除", severity: "danger" },
      global: { stubs },
    })
    await wrapper.findAll(".dlg-foot button")[0].trigger("click")
    expect(reasons(wrapper)).toEqual(["action"])
    expect(wrapper.emitted("cancel")).toHaveLength(1)

    await wrapper.findComponent(ElDialogStub).vm.$emit("update:modelValue", false)
    expect(reasons(wrapper)).toEqual(["action", "dismiss"])
    expect(wrapper.emitted("cancel")).toHaveLength(1)
  })

  it("DetailDrawer 关闭发 dismiss 并触发 close", async () => {
    const wrapper = mount(DetailDrawer, {
      props: { modelValue: true, title: "详情" },
      global: { stubs },
    })
    await wrapper.findComponent(ElDrawerStub).vm.$emit("update:modelValue", false)
    expect(reasons(wrapper)).toEqual(["dismiss"])
    expect(wrapper.emitted("close")).toHaveLength(1)
  })

  it("requestClose 暴露给宿主，programmatic 不改写 v-model 之外的语义", async () => {
    const wrapper = mount(FormDialog, {
      props: { modelValue: true, title: "新建助手", submitText: "创建" },
      global: { stubs },
    })
    ;(wrapper.vm as unknown as { requestClose: (r: string) => void }).requestClose("programmatic")
    expect(reasons(wrapper)).toEqual(["programmatic"])
    expect(wrapper.emitted("cancel")).toBeUndefined()
  })

  it("路由切换时 closeAllOverlays 关掉所有已打开的壳", async () => {
    const form = mount(FormDialog, {
      props: { modelValue: true, title: "新建助手", submitText: "创建" },
      global: { stubs },
    })
    const drawer = mount(DetailDrawer, {
      props: { modelValue: true, title: "详情" },
      global: { stubs },
    })
    const closed = mount(NoticeDialog, {
      props: { modelValue: false, title: "提示" },
      global: { stubs },
    })

    expect(openOverlayCount()).toBe(2)
    expect(closeAllOverlays("route")).toBe(2)
    expect(reasons(form)).toEqual(["route"])
    expect(reasons(drawer)).toEqual(["route"])
    expect(reasons(closed)).toEqual([])

    await form.setProps({ modelValue: false })
    await drawer.setProps({ modelValue: false })
    expect(openOverlayCount()).toBe(0)
  })
})
