import type { ReportPhase, ReportStep } from "../types"

export type FrameMark =
  | { kind: "dot"; x: number; y: number }
  | { kind: "swipe"; x: number; y: number; x2: number; y2: number }

export interface ReportFrame {
  id: string
  tool: string
  actionTool: string
  intent: string
  output: string
  think: string
  shotKey: string
  mark: FrameMark | null
  verify: boolean
  assertion: string
  stepIndex?: number
  imageIndex?: number
  phaseIndex?: number
  phaseName?: string
  role?: string
  label?: string
}

export interface PhaseFrames {
  index: number
  name: string
  exec: ReportFrame[]
  verify: ReportFrame[]
}

const SHOT_TOOLS = new Set(["adb_screenshot", "adb_screenshot_grid"])

const PLAIN_SHOT = "adb_screenshot"

const TEXT_KINDS = new Set(["text", "thinking", "hint"])

const TITLE_LIMIT = 24

const THINK_LIMIT = 110

function clamp01(value: number): number {
  return Math.min(1, Math.max(0, value))
}

function argsOf(step?: ReportStep): Record<string, unknown> {
  if (!step?.input) return {}
  try {
    const parsed = JSON.parse(step.input) as unknown
    return parsed && typeof parsed === "object" ? (parsed as Record<string, unknown>) : {}
  } catch {
    return {}
  }
}

function coord(value: unknown): number | null {
  const num = Number(value)
  return Number.isFinite(num) ? num : null
}

export function frameMark(step?: ReportStep): FrameMark | null {
  if (!step) return null
  const args = argsOf(step)
  if (step.tool === "adb_tap") {
    const x = coord(args.nx)
    const y = coord(args.ny)
    return x === null || y === null ? null : { kind: "dot", x: clamp01(x), y: clamp01(y) }
  }
  if (step.tool === "adb_swipe") {
    const x = coord(args.nx1)
    const y = coord(args.ny1)
    const x2 = coord(args.nx2)
    const y2 = coord(args.ny2)
    if (x === null || y === null || x2 === null || y2 === null) return null
    return { kind: "swipe", x: clamp01(x), y: clamp01(y), x2: clamp01(x2), y2: clamp01(y2) }
  }
  return null
}

export function frameOutput(step?: ReportStep): string {
  if (!step) return "—"
  const args = argsOf(step)
  const round = (value: unknown) => {
    const num = coord(value)
    return num === null ? "?" : String(Math.round(num * 1000) / 1000)
  }
  if (step.tool === "adb_tap") return `点 (${round(args.nx)}, ${round(args.ny)})`
  if (step.tool === "adb_swipe") {
    return `滑 (${round(args.nx1)}, ${round(args.ny1)}) → (${round(args.nx2)}, ${round(args.ny2)})`
  }
  if (step.tool === "adb_press_key") return `键 ${String(args.key || args.keycode || "?")}`
  if (step.tool === "adb_app_start") return `启动 ${String(args.package || "?")}`
  if (step.tool === "adb_app_stop") return `停止 ${String(args.package || "?")}`
  if (step.tool === "adb_app_state") return `状态 ${String(args.package || "?")}`
  if (SHOT_TOOLS.has(step.tool)) return "无按键"
  return step.tool.replace(/^adb_/, "")
}

function shotKeyOf(step?: ReportStep): string {
  return String((step?.images || [])[0]?.key || "")
}

function precedingShot(
  stepIndex: number,
  blockSteps: number[],
  byIndex: Map<number, ReportStep>,
): ReportStep | null {
  let fallback: ReportStep | null = null
  for (let i = blockSteps.length - 1; i >= 0; i -= 1) {
    const index = blockSteps[i]
    if (index >= stepIndex) continue
    const step = byIndex.get(index)
    if (!step || !shotKeyOf(step)) continue
    if (step.tool === PLAIN_SHOT) return step
    if (step.tool === "adb_screenshot_grid" && fallback === null) fallback = step
  }
  return fallback
}

function flat(text?: string): string {
  return String(text || "")
    .replace(/\s+/g, " ")
    .trim()
}

function trim(text: string, limit: number): string {
  return text.length > limit ? `${text.slice(0, limit)}…` : text
}

function frameTitle(text: string): string {
  const head = flat(text).split(/[。？！]/)[0] || "（模型未写意图）"
  return trim(head, TITLE_LIMIT)
}

function verifierFrame(
  block: ReportPhase["blocks"][number],
  byIndex: Map<number, ReportStep>,
  id: string,
): ReportFrame | null {
  let shot: ReportStep | null = null
  let assertion = ""
  for (const item of block.items || []) {
    if (item.kind !== "tool") continue
    const step = byIndex.get(Number(item.step))
    if (!step) continue
    if (SHOT_TOOLS.has(step.tool) && shotKeyOf(step)) shot = step
    if (step.tool.startsWith("GenerateStructuredOutput")) {
      assertion = flat(String(argsOf(step).message || ""))
    }
  }
  if (!shot) return null
  return {
    id,
    tool: shot.tool,
    actionTool: "",
    intent: frameTitle(assertion),
    output: "",
    think: "",
    shotKey: shotKeyOf(shot),
    mark: null,
    verify: true,
    assertion,
  }
}

interface StepMeta {
  role: string
  label: string
  phaseIndex: number
  phaseName: string
  intent: string
  assertion: string
}

export interface PhaseScreenshots {
  index: number
  name: string
  frames: ReportFrame[]
}

function chronologicalMeta(
  phases: ReportPhase[],
  byIndex: Map<number, ReportStep>,
): Map<number, StepMeta> {
  const meta = new Map<number, StepMeta>()
  for (const [phaseIndex, phase] of (phases || []).entries()) {
    for (const block of phase.blocks || []) {
      let pending: string[] = []
      let assertion = ""
      for (const item of block.items || []) {
        if (item.kind !== "tool") continue
        const step = byIndex.get(Number(item.step))
        if (!step) continue
        if (step.tool.startsWith("GenerateStructuredOutput")) {
          assertion = flat(String(argsOf(step).message || ""))
        }
      }
      for (const item of block.items || []) {
        if (TEXT_KINDS.has(item.kind)) {
          const text = flat(String(item.text || ""))
          if (text) pending.push(text)
          continue
        }
        if (item.kind !== "tool") continue
        const index = Number(item.step)
        if (Number.isFinite(index) && !meta.has(index)) {
          meta.set(index, {
            role: block.role,
            label: block.label,
            phaseIndex,
            phaseName: phase.name,
            intent: flat(pending.join(" ")),
            assertion: block.role === "verifier" ? assertion : "",
          })
        }
        pending = []
      }
    }
  }
  return meta
}

function fallbackIntent(step: ReportStep): string {
  if (step.tool === "adb_screenshot") return "查看当前屏幕"
  if (step.tool === "adb_screenshot_grid") return "环点阵定位"
  if (step.tool.startsWith("adb_")) return frameOutput(step)
  return step.tool
}

function chronologicalOutput(step: ReportStep): string {
  if (step.tool === "adb_screenshot") return "截图"
  if (step.tool === "adb_screenshot_grid") return "环点阵定位"
  return frameOutput(step)
}

export function buildChronologicalFrames(
  phases: ReportPhase[],
  steps: ReportStep[],
): ReportFrame[] {
  const byIndex = new Map(steps.map((step) => [Number(step.index), step]))
  const meta = chronologicalMeta(phases || [], byIndex)
  const frames: ReportFrame[] = []
  const ordered = [...(steps || [])].sort((a, b) => Number(a.index) - Number(b.index))
  for (const step of ordered) {
    const images = step.images || []
    if (!images.length) continue
    const stepMeta = meta.get(Number(step.index))
    images.forEach((image, imageIndex) => {
      if (!image?.key) return
      const role = stepMeta?.role || step.role || ""
      const verify = role === "verifier"
      const assertion = verify ? stepMeta?.assertion || "" : ""
      const intentText = (verify ? assertion : stepMeta?.intent || "") || fallbackIntent(step)
      frames.push({
        id: `step-${step.index}-image-${imageIndex}`,
        tool: step.tool,
        actionTool: "",
        intent: frameTitle(intentText),
        output: chronologicalOutput(step),
        think: trim(stepMeta?.intent || "", THINK_LIMIT),
        shotKey: image.key,
        mark: frameMark(step),
        verify,
        assertion,
        stepIndex: Number(step.index),
        imageIndex,
        phaseIndex: stepMeta?.phaseIndex,
        phaseName: stepMeta?.phaseName || step.sop_step || step.phase || "",
        role,
        label: stepMeta?.label || role,
      })
    })
  }
  return frames
}

export function buildPhaseScreenshots(
  phases: ReportPhase[],
  steps: ReportStep[],
): PhaseScreenshots[] {
  const frames = buildChronologicalFrames(phases, steps)
  const groups: PhaseScreenshots[] = (phases || []).map((phase, index) => ({
    index,
    name: phase.name,
    frames: [],
  }))
  const residual: PhaseScreenshots = { index: groups.length, name: "其他", frames: [] }
  for (const frame of frames) {
    let target = frame.phaseIndex !== undefined ? groups[frame.phaseIndex] : undefined
    if (!target) target = groups.find((group) => group.name === frame.phaseName)
    if (!target) target = residual
    target.frames.push(frame)
  }
  if (residual.frames.length) groups.push(residual)
  return groups.filter((group) => group.frames.length)
}

export function buildPhaseFrames(phases: ReportPhase[], steps: ReportStep[]): PhaseFrames[] {
  const byIndex = new Map(steps.map((step) => [step.index, step]))
  return (phases || []).map((phase, phaseIndex) => {
    const exec: ReportFrame[] = []
    const verify: ReportFrame[] = []
    ;(phase.blocks || []).forEach((block, blockIndex) => {
      const blockSteps = (block.items || [])
        .filter((item) => item.kind === "tool" && item.step)
        .map((item) => Number(item.step))
      const idBase = `${phaseIndex}-${blockIndex}`
      if (block.role === "verifier") {
        const frame = verifierFrame(block, byIndex, `${idBase}-v`)
        if (frame) verify.push(frame)
        return
      }
      let pending: string[] = []
      ;(block.items || []).forEach((item, itemIndex) => {
        if (TEXT_KINDS.has(item.kind)) {
          pending.push(String(item.text || ""))
          return
        }
        if (item.kind !== "tool") return
        const step = byIndex.get(Number(item.step))
        if (!step) {
          pending = []
          return
        }
        if (SHOT_TOOLS.has(step.tool) || step.tool.startsWith("GenerateStructuredOutput")) {
          pending = []
          return
        }
        const shot = precedingShot(step.index, blockSteps, byIndex)
        if (shot) {
          const intent = flat(pending.join(" "))
          exec.push({
            id: `${idBase}-${itemIndex}`,
            tool: shot.tool,
            actionTool: step.tool,
            intent: frameTitle(intent),
            output: frameOutput(step),
            think: trim(intent, THINK_LIMIT),
            shotKey: shotKeyOf(shot),
            mark: frameMark(step),
            verify: false,
            assertion: "",
          })
        }
        pending = []
      })
    })
    return { index: phaseIndex, name: phase.name, exec, verify }
  })
}
