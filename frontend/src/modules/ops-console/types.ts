export type OpsIdentity = "superuser" | "operator" | "user"

export type OpsModelKind = "chat" | "embedding"
export type OpsQuickModelKind = OpsModelKind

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
  kinds?: OpsModelKind[]
  fields: OpsCredentialField[]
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
  updated_at?: string
}

export interface OpsQuickModelCandidate {
  name: string
  model_class?: string
  context_size?: number | null
  input_types?: string[]
  dimensions?: number | null
  label?: string
}

export interface OpsQuickDiscoverInput {
  credential_type: string
  base_url: string
  api_key: string
  model_kind: OpsQuickModelKind
}

export interface OpsQuickDiscoverResult {
  models: string[]
  items?: OpsQuickModelCandidate[]
  source?: string
  reason?: string
}

export interface OpsQuickModelCreateInput {
  provider: string
  credential_type: string
  base_url: string
  api_key: string
  model_kind: OpsQuickModelKind
  model_names: string[]
  input_types: string[]
  dimensions?: number | null
  parameters?: Record<string, unknown>
}

export interface OpsQuickModelUpdateInput {
  provider: string
  credential_type: string
  base_url: string
  api_key?: string
  model_kind: OpsQuickModelKind
  model_name: string
  input_types: string[]
  parameters?: Record<string, unknown>
  dimensions?: number | null
}

export interface OpsQuickModelCreateResult {
  source?: Record<string, unknown>
  configs: OpsModelConfig[]
}

export interface OpsUserListParams {
  page: number
  page_size: number
  keyword?: string
  active?: "true" | "false"
}
