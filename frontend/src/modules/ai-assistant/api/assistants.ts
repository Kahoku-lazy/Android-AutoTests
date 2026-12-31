import djangoClient from "@/shared/api-client"
import type { DjangoResponse } from "@/shared/api-client"
import type {
  AgentModelCredentialOption,
  AssistantCard,
  SopWorkflow,
  AssistantThread,
  SkillCatalogItem,
  ThreadAttachment,
  ThreadLog,
  ThreadMessage,
  ToolCatalogDomain,
  ToolSelection,
} from "../types"

export async function listAssistants(): Promise<AssistantCard[]> {
  const { data } = await djangoClient.get<DjangoResponse<AssistantCard[]>>("/ai/assistants/")
  return data.data || []
}

export async function listAgentModelOptions(): Promise<AgentModelCredentialOption[]> {
  const { data } = await djangoClient.get<
    DjangoResponse<{ credentials: AgentModelCredentialOption[] }>
  >("/ai/agent-model-options/")
  return data.data?.credentials || []
}

export async function listToolCatalog(): Promise<ToolCatalogDomain[]> {
  const { data } = await djangoClient.get<DjangoResponse<ToolCatalogDomain[]>>("/ai/tool-catalog/")
  return data.data || []
}

export async function listSkillCatalog(): Promise<SkillCatalogItem[]> {
  const { data } = await djangoClient.get<DjangoResponse<SkillCatalogItem[]>>("/ai/skill-catalog/")
  return data.data || []
}

export async function createAssistant(payload: {
  display_name: string
  credential_model_id?: number
  model_parameters?: Record<string, unknown>
  supports_text?: boolean
  supports_image?: boolean
  system_prompt: string
  agent_kind: string
  tools: ToolSelection[]
  skills: string[]
  avatar?: File | null
}): Promise<AssistantCard> {
  const body = new FormData()
  body.set("display_name", payload.display_name)
  if (payload.credential_model_id != null) {
    body.set("credential_model_id", String(payload.credential_model_id))
    body.set("model_parameters", JSON.stringify(payload.model_parameters || {}))
    if (payload.supports_text !== undefined) {
      body.set("supports_text", String(payload.supports_text))
    }
    if (payload.supports_image !== undefined) {
      body.set("supports_image", String(payload.supports_image))
    }
  }
  body.set("system_prompt", payload.system_prompt)
  body.set("agent_kind", payload.agent_kind)
  body.set("tools", JSON.stringify(payload.tools))
  body.set("skills", JSON.stringify(payload.skills))
  if (payload.avatar) body.set("avatar", payload.avatar)
  const { data } = await djangoClient.post<DjangoResponse<AssistantCard>>("/ai/assistants/", body, {
    headers: { "Content-Type": "multipart/form-data" },
  })
  if (!data.data) throw data
  return data.data
}

export async function deleteAssistant(assistantId: string): Promise<void> {
  await djangoClient.delete(`/ai/assistants/${assistantId}/`)
}

export async function updateAssistant(
  assistantId: string,
  payload: {
    display_name: string
    credential_model_id?: number
    model_parameters?: Record<string, unknown>
    supports_text?: boolean
    supports_image?: boolean
    system_prompt: string
    agent_kind: string
    tools: ToolSelection[]
    skills: string[]
    revision?: number
    avatar?: File | null
    clearAvatar?: boolean
  },
): Promise<AssistantCard> {
  const body = new FormData()
  body.set("display_name", payload.display_name)
  if (payload.credential_model_id != null) {
    body.set("credential_model_id", String(payload.credential_model_id))
    body.set("model_parameters", JSON.stringify(payload.model_parameters || {}))
    if (payload.supports_text !== undefined) {
      body.set("supports_text", String(payload.supports_text))
    }
    if (payload.supports_image !== undefined) {
      body.set("supports_image", String(payload.supports_image))
    }
  }
  body.set("system_prompt", payload.system_prompt)
  body.set("agent_kind", payload.agent_kind)
  body.set("tools", JSON.stringify(payload.tools))
  body.set("skills", JSON.stringify(payload.skills))
  if (payload.revision !== undefined) body.set("revision", String(payload.revision))
  if (payload.avatar) body.set("avatar", payload.avatar)
  if (payload.clearAvatar) body.set("clear_avatar", "1")
  const { data } = await djangoClient.patch<DjangoResponse<AssistantCard>>(
    `/ai/assistants/${assistantId}/`,
    body,
    { headers: { "Content-Type": "multipart/form-data" } },
  )
  if (!data.data) throw data
  return data.data
}

export async function avatarUrl(assistantId: string): Promise<string> {
  const { data } = await djangoClient.get<DjangoResponse<{ avatar: string }>>(
    `/ai/assistants/${assistantId}/avatar/`,
  )
  const raw = data.data?.avatar || ""
  return raw ? `data:image/jpeg;base64,${raw}` : ""
}

export async function publishAssistant(assistantId: string): Promise<{ version: number }> {
  const { data } = await djangoClient.post<DjangoResponse<{ version: number }>>(
    `/ai/assistants/${assistantId}/publish/`,
  )
  if (!data.data) throw data
  return data.data
}

export async function publishWorkflow(workflowId: number): Promise<{ version: number }> {
  const { data } = await djangoClient.post<DjangoResponse<{ version: number }>>(
    `/ai/sop-workflows/${workflowId}/publish/`,
  )
  if (!data.data) throw data
  return data.data
}

export async function listSopWorkflows(): Promise<SopWorkflow[]> {
  const { data } = await djangoClient.get<DjangoResponse<SopWorkflow[]>>("/ai/sop-workflows/")
  return data.data || []
}

export async function createSopWorkflow(payload: {
  name: string
  orchestration: string
  kind: string
  executor_assistant_id?: string
  verifier_assistant_id?: string
  leader_assistant_id?: string
  members?: { assistant_id: string; description: string }[]
}): Promise<SopWorkflow> {
  const { data } = await djangoClient.post<DjangoResponse<SopWorkflow>>(
    "/ai/sop-workflows/",
    payload,
  )
  if (!data.data) throw data
  return data.data
}

export async function updateSopWorkflow(
  workflowId: number,
  payload: {
    name: string
    executor_assistant_id?: string
    verifier_assistant_id?: string
    leader_assistant_id?: string
    members?: { assistant_id: string; description: string }[]
    revision?: number
  },
): Promise<SopWorkflow> {
  const { data } = await djangoClient.patch<DjangoResponse<SopWorkflow>>(
    `/ai/sop-workflows/${workflowId}/`,
    payload,
  )
  if (!data.data) throw data
  return data.data
}

export async function deleteSopWorkflow(workflowId: number): Promise<void> {
  await djangoClient.delete(`/ai/sop-workflows/${workflowId}/`)
}

export async function listSessions(includeClosed = false): Promise<AssistantThread[]> {
  const suffix = includeClosed ? "?include_closed=1" : ""
  const { data } = await djangoClient.get<DjangoResponse<AssistantThread[]>>(
    `/ai/assistants/sessions/${suffix}`,
  )
  return data.data || []
}

export async function createSession(): Promise<AssistantThread> {
  const { data } = await djangoClient.post<DjangoResponse<AssistantThread>>(
    "/ai/assistants/sessions/",
  )
  if (!data.data) throw data
  return data.data
}

export async function listThreadLogs(threadId: string): Promise<ThreadLog[]> {
  const { data } = await djangoClient.get<DjangoResponse<ThreadLog[]>>(
    `/ai/assistants/threads/${threadId}/logs/`,
  )
  return data.data || []
}

export async function issueLogTicket(threadId: string, reportId: string): Promise<string> {
  const { data } = await djangoClient.post<DjangoResponse<{ ticket: string }>>(
    `/ai/assistants/threads/${threadId}/logs/${reportId}/`,
  )
  if (!data.data?.ticket) throw data
  return data.data.ticket
}

export function threadLogUrl(threadId: string, reportId: string, ticket = ""): string {
  const base = `/api/ai/assistants/threads/${threadId}/logs/${reportId}/`
  return ticket ? `${base}?ticket=${encodeURIComponent(ticket)}` : base
}

export async function pollThread(
  threadId: string,
  options: { before?: number; limit?: number } = {},
): Promise<{
  status: string
  messages: ThreadMessage[]
  has_more: boolean
  next_before: number
}> {
  const params = new URLSearchParams()
  if (options.before) params.set("before", String(options.before))
  if (options.limit) params.set("limit", String(options.limit))
  const suffix = params.toString() ? `?${params.toString()}` : ""
  const { data } = await djangoClient.get<
    DjangoResponse<{
      status: string
      messages: ThreadMessage[]
      has_more: boolean
      next_before: number
    }>
  >(`/ai/assistants/threads/${threadId}/${suffix}`)
  return data.data || { status: "idle", messages: [], has_more: false, next_before: 0 }
}

export interface ThreadStreamRow {
  seq: number
  t: string
  text?: string
  name?: string
  state?: string
  status?: string
  message?: string
}

export async function streamThread(
  threadId: string,
  after = 0,
): Promise<{ status: string; seq: number; rows: ThreadStreamRow[] }> {
  const { data } = await djangoClient.get<
    DjangoResponse<{ status: string; seq: number; rows: ThreadStreamRow[] }>
  >(`/ai/assistants/threads/${threadId}/stream/`, { params: { after } })
  return data.data || { status: "idle", seq: after, rows: [] }
}

export async function sendThread(
  threadId: string,
  content: string,
  attachmentIds: number[] = [],
  assistantId = "",
): Promise<void> {
  await djangoClient.post(`/ai/assistants/threads/${threadId}/`, {
    content,
    attachment_ids: attachmentIds,
    ...(assistantId ? { assistant_id: assistantId } : {}),
  })
}

export async function uploadThreadAttachment(
  threadId: string,
  file: File,
): Promise<ThreadAttachment> {
  const body = new FormData()
  body.set("file", file)
  const { data } = await djangoClient.post<DjangoResponse<{ attachment: ThreadAttachment }>>(
    `/ai/assistants/threads/${threadId}/attachments/`,
    body,
    { headers: { "Content-Type": "multipart/form-data" } },
  )
  if (!data.data) throw data
  return data.data.attachment
}

export async function deleteThreadAttachment(
  threadId: string,
  attachmentId: number,
): Promise<void> {
  await djangoClient.delete(`/ai/assistants/threads/${threadId}/attachments/${attachmentId}/`)
}

export async function cancelThread(threadId: string): Promise<void> {
  await djangoClient.delete(`/ai/assistants/threads/${threadId}/`)
}

export async function renameThread(
  threadId: string,
  title: string,
): Promise<{ thread_id: string; title: string }> {
  const { data } = await djangoClient.patch<DjangoResponse<{ thread_id: string; title: string }>>(
    `/ai/assistants/threads/${threadId}/`,
    { title },
  )
  if (!data.data) throw data
  return data.data
}

export async function deleteThread(threadId: string): Promise<void> {
  await djangoClient.post(`/ai/assistants/threads/${threadId}/delete/`)
}
