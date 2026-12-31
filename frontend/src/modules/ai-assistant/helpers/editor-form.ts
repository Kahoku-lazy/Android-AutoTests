import type { AgentKind, AssistantCard, ToolSelection } from "../types"

export interface EditorForm {
  displayName: string
  credentialModelId: number | null
  modelParameters: string
  supportsText: boolean
  supportsImage: boolean
  systemPrompt: string
  agentKind: AgentKind | ""
  domain: string
  preset: "all" | "readonly"
  removed: string[]
  skills: string[]
}

export function blankForm(): EditorForm {
  return {
    displayName: "",
    credentialModelId: null,
    modelParameters: "{}",
    supportsText: true,
    supportsImage: false,
    systemPrompt: "",
    agentKind: "",
    domain: "",
    preset: "readonly",
    removed: [],
    skills: [],
  }
}

export function formFromCard(card: AssistantCard): EditorForm {
  const first = card.tools?.[0]
  return {
    displayName: card.display_name,
    credentialModelId: card.credential_model_id ?? null,
    modelParameters: JSON.stringify(card.model_parameters || {}),
    supportsText: Boolean(card.supports_text),
    supportsImage: Boolean(card.supports_image),
    systemPrompt: card.system_prompt || "",
    agentKind: card.agent_kind || "",
    domain: first?.domain || "",
    preset: first?.preset || "readonly",
    removed: [...(first?.remove || [])],
    skills: [...(card.skills || [])],
  }
}

export function toToolSelection(form: EditorForm): ToolSelection[] {
  if (!form.domain) return []
  return [{ domain: form.domain, preset: form.preset, add: [], remove: [...form.removed] }]
}

export function toSkillSelection(form: EditorForm): string[] {
  return [...new Set(form.skills)]
}
