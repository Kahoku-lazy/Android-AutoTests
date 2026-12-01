export const ATTACHMENT_ACCEPT = [
  ".md",
  ".markdown",
  ".txt",
  ".yaml",
  ".yml",
  ".json",
  ".csv",
  ".docx",
  ".pdf",
  ".png",
  ".jpg",
  ".jpeg",
  ".webp",
  ".gif",
  ".bmp",
].join(",")

export const MAX_ATTACHMENTS = 5
export const MAX_ATTACHMENT_BYTES = 20 * 1024 * 1024
export const COMPOSER_MAX_HEIGHT = 200

const ACCEPTED_SUFFIXES = ATTACHMENT_ACCEPT.split(",")

export function suffixOf(name: string): string {
  const dot = name.lastIndexOf(".")
  return dot < 0 ? "" : name.slice(dot).toLowerCase()
}

export function formatBytes(size: number): string {
  if (!Number.isFinite(size) || size <= 0) return "0 B"
  if (size >= 1024 * 1024) return `${(size / (1024 * 1024)).toFixed(1)} MB`
  if (size >= 1024) return `${(size / 1024).toFixed(1)} KB`
  return `${Math.round(size)} B`
}

export function shouldSendOnKey(event: {
  key: string
  ctrlKey: boolean
  metaKey: boolean
}): boolean {
  return event.key === "Enter" && (event.ctrlKey || event.metaKey)
}

export function attachmentRejectReason(
  file: { name: string; size: number },
  existingCount: number,
): string {
  if (existingCount >= MAX_ATTACHMENTS) return `最多 ${MAX_ATTACHMENTS} 个附件`
  if (!ACCEPTED_SUFFIXES.includes(suffixOf(file.name || ""))) {
    return "不支持的类型（只接受图片与 md/txt/yaml/json/csv/docx/pdf）"
  }
  if (file.size > MAX_ATTACHMENT_BYTES) return "文件过大（单个不超过 20MB）"
  return ""
}

export function composerHint(running: boolean, locked: boolean): string {
  if (locked) return "助手还是草稿，发布后才能对话"
  if (running) return "这一轮还在跑，等它结束再发下一句"
  return "Enter 换行，Ctrl+Enter 发送"
}

export function canSubmit(input: {
  text: string
  attachmentCount: number
  running: boolean
  locked: boolean
  uploading: boolean
}): boolean {
  if (input.running || input.locked || input.uploading) return false
  return Boolean(input.text.trim()) || input.attachmentCount > 0
}
