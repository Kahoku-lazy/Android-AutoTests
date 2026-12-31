export type OpsIdentity = "superuser" | "operator" | "user"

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

export type OpsApiProtocol =
  | "openai_compatible"
  | "dashscope"
  | "deepseek"
  | "anthropic"
  | "gemini"
  | "ollama"

export interface OpsApiCredentialInput {
  api_protocol: OpsApiProtocol
  base_url: string
  api_key: string
}

export interface OpsApiModelInfo {
  id?: number
  model_id: string
  display_name: string
  owned_by: string
  model_kind?: string
  model_class?: string
  dimensions?: number | null
  metadata: Record<string, unknown>
  fetched_at?: string
}

export interface OpsApiModelListResult {
  count: number
  models: OpsApiModelInfo[]
}

export interface OpsApiCredentialCreateInput extends OpsApiCredentialInput {
  name: string
  models: OpsApiModelInfo[]
}

export interface OpsSavedApiCredential {
  id: number
  name: string
  api_protocol: OpsApiProtocol
  base_url: string
  api_key_hint: string
  has_api_key: boolean
  last_fetched_at: string | null
}

export interface OpsApiCredentialCreateResult extends OpsApiModelListResult {
  credential: OpsSavedApiCredential
}

export interface OpsCredentialModelRow {
  row_key: string
  id: number | null
  credential_id: number
  credential_name: string
  api_protocol: OpsApiProtocol
  base_url: string
  api_key_hint: string
  model_id: string
  display_name: string
  owned_by: string
  model_kind: string
  model_class: string
  dimensions: number | null
  fetched_at: string | null
  updated_at?: string
}

export interface OpsCredentialModelClassificationUpdate {
  model_kind?: string
  model_class?: string
  dimensions?: number | null
}

export interface OpsCredentialModelDeleteResult {
  deleted_model_id: number
  credential_id: number
  credential_deleted: boolean
}

export interface OpsUserListParams {
  page: number
  page_size: number
  keyword?: string
  active?: "true" | "false"
}
