import { describe, expect, it, vi } from "vitest"
import { mount } from "@vue/test-utils"
import { defineComponent, nextTick, ref } from "vue"
import SheetRowDrawer from "@/modules/case-manager/components/SheetRowDrawer.vue"
import { hasUnsavedChanges } from "@/shared/composables/useUnsavedChanges"
import { runLogout } from "@/shared/helpers/logout"
import { useUnsavedGuard } from "@/modules/case-manager/composables/useUnsavedGuard"
import type { CaseRow } from "@/modules/case-manager/types"

const row = {
  id: "TC-1",
  priority: "P1",
  system: "ANDROID",
  business_type: "功能",
  module: "家电",
  title: "用户登录",
  precondition: "",
  steps: [{ action: "打开 APP", assertion: "看到首页" }],
  updated_at: "2026-12-07T00:00:00Z",
} as unknown as CaseRow

const ElInputStub = {
  name: "ElInput",
  props: ["modelValue", "type", "maxlength", "placeholder", "autosize"],
  emits: ["update:modelValue"],
  template: `<input :value="modelValue" @input="$emit('update:modelValue', $event.target.value)" />`,
}

const ElSelectStub = {
  name: "ElSelect",
  props: ["modelValue"],
  emits: ["update:modelValue"],
  template: `<select :value="modelValue" @change="$emit('update:modelValue', $event.target.value)"><slot /></select>`,
}

const ElDrawerStub = {
  name: "ElDrawer",
  props: ["modelValue", "title", "size", "beforeClose", "closeOnClickModal"],
  emits: ["update:modelValue"],
  template: `<section class="drw"><header><slot name="header" /></header><div class="drw-body"><slot /></div><footer><slot name="footer" /></footer></section>`,
}

const stubs = {
  "el-input": ElInputStub,
  "el-select": ElSelectStub,
  "el-option": { template: "<option />" },
  "el-drawer": ElDrawerStub,
  "DoodleBtn": { template: "<button><slot /></button>" },
}

const Harness = defineComponent({
  components: { SheetRowDrawer },
  setup() {
    const open = ref(true)
    const drawerDirty = ref(false)
    useUnsavedGuard(() => drawerDirty.value)
    return { open, drawerDirty, row }
  },
  template: `<SheetRowDrawer :model-value="open" :row="row" mode="edit" @update:model-value="open = $event" @dirty-change="drawerDirty = $event" />`,
})

describe("[P0] 抽屉改动进全局未保存登记", () => {
  it("改标题后 dirty-change 变 true，全局 hasUnsavedChanges 同步为 true", async () => {
    const wrapper = mount(Harness, { global: { stubs } })
    await nextTick()
    await nextTick()
    expect(hasUnsavedChanges()).toBe(false)

    const title = wrapper.findAll("input").find((node) => node.element.value === "用户登录")
    expect(title).toBeTruthy()
    await title!.setValue("用户登录（改）")
    await nextTick()
    await nextTick()

    const drawer = wrapper.findComponent(SheetRowDrawer)
    const events = drawer.emitted("dirty-change") ?? []
    expect(events[events.length - 1]).toEqual([true])
    expect(hasUnsavedChanges()).toBe(true)

    wrapper.unmount()
    expect(hasUnsavedChanges()).toBe(false)
  })

  it("全局登记为 true 时 runLogout 会先弹确认，用户取消则不退出", async () => {
    const registry = { dirty: true }
    const confirmDiscard = vi.fn().mockResolvedValue(false)
    const clearSession = vi.fn()
    const revoked = vi.fn()

    const result = await runLogout({
      hasUnsaved: () => registry.dirty,
      confirmDiscard,
      revoke: revoked,
      clearSession,
      goToLogin: () => {},
    })

    expect(confirmDiscard).toHaveBeenCalledTimes(1)
    expect(revoked).not.toHaveBeenCalled()
    expect(clearSession).not.toHaveBeenCalled()
    expect(result).toBe(false)
  })

  it("没有未保存改动时 runLogout 不弹确认直接退出", async () => {
    const confirmDiscard = vi.fn()
    const clearSession = vi.fn()
    const goToLogin = vi.fn()

    const result = await runLogout({
      hasUnsaved: () => false,
      confirmDiscard,
      revoke: async () => {},
      clearSession,
      goToLogin,
    })

    expect(confirmDiscard).not.toHaveBeenCalled()
    expect(clearSession).toHaveBeenCalledTimes(1)
    expect(goToLogin).toHaveBeenCalledTimes(1)
    expect(result).toBe(true)
  })
})
