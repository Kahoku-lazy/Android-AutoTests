export type OpsIdentity = "superuser" | "operator" | "user"

export type OpsModelKind = "chat" | "tts" | "asr" | "realtime" | "embedding"

export interface OpsUser {
  id: number
  username: string
  email: string
  identity: OpsIdentity
  is_active: boolean
  date_joined: string
  last_login: string
}

export interface OpsUserPage {
  users: OpsUser[]
  total: number
  page: number
  page_size: number
}

export type OpsStatusFilter = "all" | "active" | "inactive"

export interface OpsBatchRow {
  user_id: number
  outcome: "disabled" | "skipped" | "rejected"
  reason: string
}

export interface OpsBatchDisableResult {
  results: OpsBatchRow[]
  counts: { disabled: number; skipped: number; rejected: number }
}

export interface OpsPurgeResult {
  deleted: number[]
}

export interface OpsModelConfig {
  id: number
  provider: string
  model_class?: string
  model_kind?: OpsModelKind
  parameters?: Record<string, unknown>
  input_types?: string[] | null
  context_size?: number | null
  enabled?: boolean
  voice?: string
  dimensions?: number | null
  api_key_env: string
  base_url: string
  model_name: string
}

export interface OpsModelConfigInput {
  provider: string
  model_class?: string
  model_kind?: OpsModelKind
  parameters?: Record<string, unknown>
  input_types?: string[] | null
  context_size?: number | null
  enabled?: boolean
  voice?: string
  dimensions?: number | null
  api_key_env: string
  base_url: string
  model_name: string
}

export interface OpsUserListParams {
  page: number
  page_size: number
  keyword?: string
  active?: "true" | "false"
}
