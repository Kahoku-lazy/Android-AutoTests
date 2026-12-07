export type OverlayCloseReason = "action" | "dismiss" | "programmatic" | "route"

export const OVERLAY_CLOSE_REASONS: readonly OverlayCloseReason[] = [
  "action",
  "dismiss",
  "programmatic",
  "route",
] as const
