import { escapeHtml } from "./html"

const REVOKE_MS = 60_000

const SANDBOX_FLAGS = "allow-scripts allow-popups"

export function buildSandboxedReportDocument(content: string): string {
  return `<!doctype html><html><head><meta charset="utf-8"><title>报告</title><style>html,body{margin:0;height:100%;background:#fff}iframe{width:100%;height:100%;border:0}</style></head><body><iframe sandbox="${SANDBOX_FLAGS}" srcdoc="${escapeHtml(content)}"></iframe></body></html>`
}

export function openSandboxedReport(content: string): void {
  const url = URL.createObjectURL(
    new Blob([buildSandboxedReportDocument(content)], { type: "text/html" }),
  )
  window.open(url, "_blank", "noopener")
  window.setTimeout(() => URL.revokeObjectURL(url), REVOKE_MS)
}
