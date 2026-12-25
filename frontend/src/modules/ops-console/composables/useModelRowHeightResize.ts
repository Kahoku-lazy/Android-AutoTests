import { onBeforeUnmount, ref } from "vue"

export const MODEL_ROW_HEIGHT_MIN = 32
export const MODEL_ROW_HEIGHT_STEP = 8

interface ResizableRow {
  id: number | string
}

interface ResizeSession {
  key: string
  pointerId: number | undefined
  startY: number
  startHeight: number
}

export function clampModelRowHeight(value: number): number {
  if (!Number.isFinite(value)) return MODEL_ROW_HEIGHT_MIN
  return Math.max(MODEL_ROW_HEIGHT_MIN, Math.round(value))
}

/**
 * 模型配置表格的行高调整：未手动调整的行保持内容自适应，
 * 拖动后按模型 id 记录固定高度，双击或 Home 键恢复自适应。
 */
export function useModelRowHeightResize() {
  const heights = ref<Record<string, number>>({})
  const resizingKey = ref("")
  let session: ResizeSession | null = null

  function keyOf(row: ResizableRow): string {
    return String(row.id)
  }

  function measuredHeightFrom(target: EventTarget | null): number {
    const element = target instanceof HTMLElement ? target : null
    const row = element?.closest("tr")
    return row?.getBoundingClientRect().height || 0
  }

  function currentHeight(row: ResizableRow, target: EventTarget | null): number {
    const stored = heights.value[keyOf(row)]
    if (stored != null) return stored
    return measuredHeightFrom(target) || MODEL_ROW_HEIGHT_MIN
  }

  function setHeight(row: ResizableRow, value: number): void {
    heights.value = {
      ...heights.value,
      [keyOf(row)]: clampModelRowHeight(value),
    }
  }

  function resetRowHeight(row: ResizableRow): void {
    const next = { ...heights.value }
    delete next[keyOf(row)]
    heights.value = next
  }

  function rowStyle({ row }: { row: ResizableRow }): Record<string, string> {
    const height = heights.value[keyOf(row)]
    return height != null ? { height: `${height}px` } : {}
  }

  function isResizingRow(row: ResizableRow): boolean {
    return resizingKey.value === keyOf(row)
  }

  function onPointerMove(event: PointerEvent): void {
    if (!session) return
    if (
      session.pointerId !== undefined &&
      event.pointerId !== undefined &&
      event.pointerId !== session.pointerId
    ) {
      return
    }
    if (!Number.isFinite(event.clientY)) return
    setHeight({ id: session.key }, session.startHeight + event.clientY - session.startY)
  }

  function onPointerEnd(event: PointerEvent): void {
    if (!session) return
    if (
      session.pointerId !== undefined &&
      event.pointerId !== undefined &&
      event.pointerId !== session.pointerId
    ) {
      return
    }
    finishResize()
  }

  function finishResize(): void {
    if (session) {
      window.removeEventListener("pointermove", onPointerMove)
      window.removeEventListener("pointerup", onPointerEnd)
      window.removeEventListener("pointercancel", onPointerEnd)
    }
    session = null
    resizingKey.value = ""
  }

  function startRowResize(event: PointerEvent, row: ResizableRow): void {
    if (event.button !== undefined && event.button !== 0) return
    finishResize()
    const handle = event.currentTarget instanceof HTMLElement ? event.currentTarget : null
    session = {
      key: keyOf(row),
      pointerId: event.pointerId,
      startY: event.clientY,
      startHeight: currentHeight(row, handle),
    }
    resizingKey.value = session.key
    window.addEventListener("pointermove", onPointerMove)
    window.addEventListener("pointerup", onPointerEnd)
    window.addEventListener("pointercancel", onPointerEnd)
    handle?.focus({ preventScroll: true })
    event.preventDefault()
  }

  function nudgeRowHeight(event: KeyboardEvent, row: ResizableRow): void {
    if (event.key === "Home") {
      event.preventDefault()
      resetRowHeight(row)
      return
    }
    let delta = 0
    if (event.key === "ArrowDown") delta = MODEL_ROW_HEIGHT_STEP
    else if (event.key === "ArrowUp") delta = -MODEL_ROW_HEIGHT_STEP
    if (!delta) return
    event.preventDefault()
    setHeight(row, currentHeight(row, event.currentTarget) + delta)
  }

  onBeforeUnmount(finishResize)

  return {
    rowStyle,
    isResizingRow,
    startRowResize,
    resetRowHeight,
    nudgeRowHeight,
  }
}
