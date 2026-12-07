import { ElMessageBox } from "element-plus"

export type ConfirmSeverity = "danger" | "warning" | "info"

interface DecisionBase {
  title: string
  message: string
  cancelText?: string
}

export type DecisionOptions = DecisionBase &
  (
    | { severity: "danger"; confirmText: string }
    | { severity: "warning" | "info"; confirmText?: string }
  )

export type InputDecisionOptions = DecisionOptions & {
  placeholder?: string
  validate: (value: string) => true | string
  expected?: string
}

const SEVERITY_UI = {
  danger: { type: "error", confirmButtonClass: "el-button--danger" },
  warning: { type: "warning", confirmButtonClass: "" },
  info: { type: "info", confirmButtonClass: "" },
} as const

function baseOptions(options: DecisionOptions) {
  const ui = SEVERITY_UI[options.severity]
  return {
    type: ui.type,
    confirmButtonText: options.confirmText ?? "确认",
    cancelButtonText: options.cancelText ?? "取消",
    confirmButtonClass: ui.confirmButtonClass || undefined,
    closeOnClickModal: false,
    dangerouslyUseHTMLString: false,
    distinguishCancelAndClose: false,
  }
}

export async function confirmDecision(options: DecisionOptions): Promise<boolean> {
  try {
    await ElMessageBox.confirm(options.message, options.title, baseOptions(options))
    return true
  } catch {
    return false
  }
}

export async function confirmInput(options: InputDecisionOptions): Promise<string | null> {
  try {
    const { value } = await ElMessageBox.prompt(options.message, options.title, {
      ...baseOptions(options),
      inputPlaceholder: options.placeholder,
      inputValidator: (input: string) => {
        if (options.expected !== undefined && input !== options.expected) {
          return `请输入「${options.expected}」`
        }
        return options.validate(input)
      },
    })
    if (options.expected !== undefined && value !== options.expected) return null
    return String(value)
  } catch {
    return null
  }
}
