export type OpsIdentity = "superuser" | "operator" | "user"

export type OpsModelKind = "chat" | "tts" | "asr" | "realtime" | "embedding"

export interface OpsCredentialField {
  name: string
  label: string
  type: string
  default: unknown
  description: string
  required: boolean
}

export interface OpsCredentialOption {
  type: string
  label: string
  description: string
  api_key_required: boolean
  fields: OpsCredentialField[]
}

export interface OpsModelSource {
  id: number
  name: string
  credential_type: string
  api_key_env: string
  connection: Record<string, unknown>
  kinds: OpsModelKind[]
  sort_order: number
}

export interface OpsModelSourceInput {
  name: string
  credential_type: string
  api_key_env: string
  connection: Record<string, unknown>
  sort_order?: number
}

export interface OpsModelCard {
  name: string
  label: string
  status: string
  model_class: string
  input_types: string[]
  output_types: string[]
  context_size: number | null
  dimensions: number | null
  parameter_schema: Record<string, unknown>
}

export interface OpsModelClass {
  model_class: string
  default_parameter_schema: Record<string, unknown>
  models: OpsModelCard[]
}

export interface OpsModelCatalog {
  credential_type: string
  model_kind: string
  model_classes: OpsModelClass[]
}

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
  source?: string
  credential_type?: string
  connection?: Record<string, unknown>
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
  source: string
  model_class?: string
  model_kind?: OpsModelKind
  parameters?: Record<string, unknown>
  input_types?: string[] | null
  context_size?: number | null
  enabled?: boolean
  voice?: string
  dimensions?: number | null
  model_name: string
}

export interface OpsModelDiscoverInput {
  source: string
}

export interface OpsUserListParams {
  page: number
  page_size: number
  keyword?: string
  active?: "true" | "false"
}
