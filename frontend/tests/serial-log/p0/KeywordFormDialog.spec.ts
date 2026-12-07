import { describe, expect, it } from "vitest"
import { mount } from "@vue/test-utils"
import { nextTick } from "vue"
import ElementPlus from "element-plus"
import KeywordFormDialog from "@/modules/serial-log/components/KeywordFormDialog.vue"
import type { LogKeywordRow } from "@/modules/serial-log/helpers/log-keyword-rows"

const SCOPE_OPTIONS = [
  { value: "*", label: "通用" },
  { value: "H6601", label: "H6601专用" },
]

const EDIT_ROW: LogKeywordRow = {
  key: "switch_on|设备开关|0|打开设备成功|*",
  rowId: 5,
  keyword: "switch_on",
  module: "设备开关",
  featureId: 0,
  featureName: "打开设备成功",
  scope: "*",
}

async function mountDialog(editRow: LogKeywordRow | null = null) {
  const wrapper = mount(KeywordFormDialog, {
    props: { visible: false, editRow, scopeOptions: SCOPE_OPTIONS, saving: false, error: "" },
    global: { plugins: [ElementPlus] },
    attachTo: document.body,
  })
  await wrapper.setProps({ visible: true })
  await nextTick()
  await nextTick()
  return wrapper
}

function inputOf(id: string): HTMLInputElement {
  const el = document.querySelector(id) as HTMLInputElement | null
  if (!el) throw new Error(`input not found: ${id}`)
  return el
}

function typeInto(id: string, value: string): void {
  const el = inputOf(id)
  el.value = value
  el.dispatchEvent(new Event("input"))
}

function clickSave(): void {
  const buttons = Array.from(document.querySelectorAll("button"))
  const save = buttons.find((b) => (b.textContent ?? "").includes("保存"))
  if (!save) throw new Error("save button not found")
  ;(save as HTMLElement).click()
}

describe("[P0] KeywordFormDialog", () => {
  it("新建打开清表单，范围默认通用", async () => {
    const wrapper = await mountDialog()
    expect(inputOf("#kf-keyword").value).toBe("")
    expect(inputOf("#kf-module").value).toBe("")
    expect(inputOf("#kf-feature").value).toBe("")
    expect(inputOf("#kf-feature-id").value).toBe("")
    wrapper.unmount()
  })

  it("编辑打开回填行值", async () => {
    const wrapper = await mountDialog(EDIT_ROW)
    expect(inputOf("#kf-keyword").value).toBe("switch_on")
    expect(inputOf("#kf-module").value).toBe("设备开关")
    expect(inputOf("#kf-feature").value).toBe("打开设备成功")
    expect(inputOf("#kf-feature-id").value).toBe("0")
    wrapper.unmount()
  })

  it("必填缺失本地拦截，不 emit submit", async () => {
    const wrapper = await mountDialog()
    clickSave()
    await nextTick()
    expect(wrapper.emitted("submit")).toBeUndefined()
    expect(document.querySelector(".kf-err")?.textContent ?? "").toContain("关键词必填")
    wrapper.unmount()
  })

  it("合法输入 emit 提交载荷", async () => {
    const wrapper = await mountDialog()
    typeInto("#kf-keyword", "h6601_boot")
    typeInto("#kf-module", "设备开关")
    typeInto("#kf-feature", "H6601开机完成")
    await nextTick()
    clickSave()
    await nextTick()
    const emitted = wrapper.emitted("submit")
    expect(emitted).toBeTruthy()
    expect(emitted![0][0]).toEqual({
      keyword: "h6601_boot",
      module: "设备开关",
      feature: "H6601开机完成",
      scope: "*",
    })
    wrapper.unmount()
  })
})
