import type { OverlayCloseReason } from "@/shared/components/patterns/overlay-close"

type OverlayCloser = (reason: OverlayCloseReason) => void

interface CloserEntry {
  closer: OverlayCloser
  isOpen: () => boolean
}

const entries = new Set<CloserEntry>()

export function registerOverlayCloser(closer: OverlayCloser, isOpen: () => boolean): () => void {
  const entry: CloserEntry = { closer, isOpen }
  entries.add(entry)
  return () => {
    entries.delete(entry)
  }
}

export function closeAllOverlays(reason: OverlayCloseReason = "route"): number {
  let closed = 0
  for (const entry of Array.from(entries)) {
    if (!entry.isOpen()) continue
    entry.closer(reason)
    closed += 1
  }
  return closed
}

export function openOverlayCount(): number {
  let count = 0
  for (const entry of entries) {
    if (entry.isOpen()) count += 1
  }
  return count
}
