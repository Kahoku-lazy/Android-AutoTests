import { onBeforeUnmount, useId, watch } from "vue"
import type { OverlayCloseReason } from "@/shared/components/patterns/overlay-close"
import { registerOverlayCloser } from "./overlay-stack"

export interface OverlayGuardHandle {
  id: string
  reportClose: (reason?: OverlayCloseReason) => void
}

export function useOverlayGuard(
  template: string,
  isOpen: () => boolean,
  requestClose: (reason: OverlayCloseReason) => void,
): OverlayGuardHandle {
  const id = useId()

  watch(
    isOpen,
    (open) => {
      if (open) window.__overlayGuard?.open({ id, template })
      else window.__overlayGuard?.close(id, "dismiss")
    },
    { immediate: true },
  )

  const unregister = registerOverlayCloser(requestClose, isOpen)

  onBeforeUnmount(() => {
    unregister()
    window.__overlayGuard?.close(id, "programmatic")
  })

  return {
    id,
    reportClose(reason?: OverlayCloseReason) {
      window.__overlayGuard?.close(id, reason)
    },
  }
}
