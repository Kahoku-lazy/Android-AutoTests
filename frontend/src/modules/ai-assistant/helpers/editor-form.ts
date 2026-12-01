import type { AgentKind, AssistantCard, ToolSelection } from "../types"

export interface EditorForm {
  displayName: string
  modelConfigId: number | null
  systemPrompt: string
  agentKind: AgentKind | ""
  domain: string
  preset: "all" | "readonly"
  removed: string[]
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
  }
}

export function toToolSelection(form: EditorForm): ToolSelection[] {
  if (!form.domain) return []
  return [{ domain: form.domain, preset: form.preset, add: [], remove: [...form.removed] }]
}
