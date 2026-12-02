import type { AgentKind, AssistantCard, ToolSelection } from "../types"

export interface EditorForm {
  displayName: string
  modelConfigId: number | null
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
    modelConfigId: null,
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
    modelConfigId: card.model_config_id,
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
