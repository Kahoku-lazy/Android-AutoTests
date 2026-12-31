export type AgentKind = "executor" | "verifier" | "planner"

export interface AssistantCard {
  assistant_id: string
  display_name: string
  has_avatar: boolean
  marker: string
  credential_model_id?: number | null
  credential_id?: number | null
  model_kind?: string
  model_class?: string
  model_parameters?: Record<string, unknown>
  supports_text?: boolean
  supports_image?: boolean
  provider: string
  api_key_env: string
  model_name: string
  base_url: string
  system_prompt: string
  agent_kind: AgentKind | ""
  tools: ToolSelection[]
  skills?: string[]
  release_state?: string
  revision?: number
}

export interface ToolSelection {
  domain: string
  preset: "all" | "readonly"
  add: string[]
  remove: string[]
}

export interface ToolCatalogDomain {
  domain: string
  label: string
  presets: { id: "all" | "readonly"; label: string }[]
  tools: { name: string; description: string; read_only: boolean }[]
}

export interface SkillCatalogItem {
  name: string
  description: string
  category: "platform" | "admin" | "general"
  tools: { domain: string; preset: string }[]
}

export interface WorkflowMember {
  assistant_id: string
  description: string
}

export interface SopWorkflow {
  id: number
  name: string
  orchestration?: "sop" | "goal" | "team"
  kind?: "ui_automation" | "case_authoring" | "requirement_breakdown"
  executor_assistant_id: string
  verifier_assistant_id: string
  leader_assistant_id?: string
  members?: WorkflowMember[]
  release_state?: string
  revision?: number
}

export interface SopWorkflowCard {
  id: number
  name: string
  orchestration: "sop" | "goal" | "team"
  kind: "ui_automation" | "case_authoring" | "requirement_breakdown"
  executor_name: string
  verifier_name: string
  leader_name: string
  member_count: number

  marker: string
  release_state?: string
}

export type MarkerTile =
  { kind: "assistant"; card: AssistantCard } | { kind: "workflow"; card: SopWorkflowCard }

export interface AgentModelOption {
  id: number
  model_id: string
  display_name: string
  model_kind: string
  model_class: string
}

export interface AgentModelCredentialOption {
  id: number
  name: string
  api_protocol: string
  base_url: string
  models: AgentModelOption[]
}

export interface AssistantThread {
  thread_id: string
  status: string
  title: string
  assistant_id?: string
  closed_at?: string
}

export interface ThreadAttachment {
  id: number
  name: string
  kind: "image" | "document"
  size: number
  thumb: string
  thumb_url?: string
}

export interface ThreadMessage {
  id?: number
  role: "user" | "assistant"
  assistant_id?: string
  report_id?: string
  content: string
  attachments?: ThreadAttachment[]
  created_at: string
}

export interface ThreadLog {
  report_id: string
  assistant_id?: string
  summary: string

  created_at: string
  writing: boolean
}
