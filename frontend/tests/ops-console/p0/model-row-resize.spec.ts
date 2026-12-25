import { describe, expect, it, vi } from "vitest"
import { defineComponent, h, nextTick } from "vue"
import { mount } from "@vue/test-utils"
import {
  clampModelRowHeight,
  MODEL_ROW_HEIGHT_MIN,
  MODEL_ROW_HEIGHT_STEP,
  useModelRowHeightResize,
} from "@/modules/ops-console/composables/useModelRowHeightResize"

const ROW = { id: 7 }

function mountResizableRow(initialHeight = 50) {
  let api: ReturnType<typeof useModelRowHeightResize>
  const wrapper = mount(
    defineComponent({
      setup() {
        api = useModelRowHeightResize()
        return () =>
          h("table", [
            h("tbody", [
              h("tr", { class: "row", style: api.rowStyle({ row: ROW }) }, [
                h("td", [
                  h("button", {
                    class: "row-resizer",
                    onPointerdown: (event: PointerEvent) => api.startRowResize(event, ROW),
                    onKeydown: (event: KeyboardEvent) => api.nudgeRowHeight(event, ROW),
                    onDblclick: () => api.resetRowHeight(ROW),
                  }),
                ]),
                h("td", "content"),
              ]),
            ]),
          ])
      },
    }),
  )
  const row = wrapper.find(".row").element as HTMLElement
  vi.spyOn(row, "getBoundingClientRect").mockReturnValue({
    height: initialHeight,
  } as DOMRect)
  return { wrapper, api: api!, row }
}

function pointerdown(clientY = 100, button = 0) {
  return new MouseEvent("pointerdown", { bubbles: true, clientY, button })
}

function pointermove(clientY: number) {
  return new MouseEvent("pointermove", { clientY })
}

describe("[P0] 模型配置表格行高调整", () => {
  it("从当前自适应高度开始拖动，拖动期间实时更新，松手后保持并结束调整态", async () => {
    const { wrapper, api, row } = mountResizableRow(50)
    expect(api.rowStyle({ row: ROW })).toEqual({})

    wrapper.find(".row-resizer").element.dispatchEvent(pointerdown())
    expect(api.isResizingRow(ROW)).toBe(true)

    window.dispatchEvent(pointermove(130))
    await nextTick()
    expect(row.style.height).toBe("80px")

    window.dispatchEvent(new MouseEvent("pointerup", { clientY: 130 }))
    expect(api.isResizingRow(ROW)).toBe(false)

    window.dispatchEvent(pointermove(500))
    await nextTick()
    expect(row.style.height).toBe("80px")
  })

  it("最小高度受保护，双击和 Home 键恢复内容自适应", async () => {
    const { wrapper, row } = mountResizableRow(50)

    wrapper.find(".row-resizer").element.dispatchEvent(pointerdown())
    window.dispatchEvent(pointermove(-200))
    await nextTick()
    expect(row.style.height).toBe(`${MODEL_ROW_HEIGHT_MIN}px`)
    window.dispatchEvent(new MouseEvent("pointerup"))

    await wrapper.find(".row-resizer").trigger("dblclick")
    await nextTick()
    expect(row.style.height).toBe("")

    await wrapper.find(".row-resizer").trigger("keydown", { key: "ArrowDown" })
    await nextTick()
    expect(row.style.height).toBe(`${50 + MODEL_ROW_HEIGHT_STEP}px`)

    await wrapper.find(".row-resizer").trigger("keydown", { key: "ArrowUp" })
    await nextTick()
    expect(row.style.height).toBe("50px")

    await wrapper.find(".row-resizer").trigger("keydown", { key: "Home" })
    await nextTick()
    expect(row.style.height).toBe("")
  })

  it("忽略非主键拖动，非法高度回落到最小值", () => {
    const { wrapper, api } = mountResizableRow(50)
    wrapper.find(".row-resizer").element.dispatchEvent(pointerdown(100, 2))
    expect(api.isResizingRow(ROW)).toBe(false)

    wrapper.find(".row-resizer").element.dispatchEvent(pointerdown())
    window.dispatchEvent(new MouseEvent("pointerup"))

    expect(clampModelRowHeight(Number.NaN)).toBe(MODEL_ROW_HEIGHT_MIN)
    expect(clampModelRowHeight(20)).toBe(MODEL_ROW_HEIGHT_MIN)
    expect(clampModelRowHeight(80.4)).toBe(80)
  })
})
