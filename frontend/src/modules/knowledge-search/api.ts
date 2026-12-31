import djangoClient, { type DjangoResponse } from "@/shared/api-client"
import type {
  ModelConfigOption,
  IndexOutcome,
  KnowledgeModuleRow,
  ModulePayload,
  QueryResult,
  RetrievalSettings,
} from "./types"

export async function fetchKnowledgeModules(): Promise<{
  status: boolean
  data?: { modules?: KnowledgeModuleRow[] }
  message?: string
}> {
  const { data } = await djangoClient.get("/knowledge-search/modules/")
  return data
}

export async function createKnowledgeModule(payload: ModulePayload): Promise<{
  status: boolean
  data?: KnowledgeModuleRow
  message?: string
}> {
  const { data } = await djangoClient.post("/knowledge-search/modules/", payload)
  return data
}

export async function updateKnowledgeModule(
  id: number,
  payload: Partial<ModulePayload>,
): Promise<{ status: boolean; data?: KnowledgeModuleRow; message?: string }> {
  const { data } = await djangoClient.patch(`/knowledge-search/modules/${id}/`, payload)
  return data
}

export async function deleteKnowledgeModule(id: number): Promise<{
  status: boolean
  data?: { deleted: boolean }
  message?: string
}> {
  const { data } = await djangoClient.delete(`/knowledge-search/modules/${id}/`)
  return data
}

export async function indexKnowledgeModule(id: number): Promise<{
  status: boolean
  data?: IndexOutcome
  message?: string
}> {
  const { data } = await djangoClient.post(`/knowledge-search/modules/${id}/index/`, {})
  return data
}

export async function fetchRetrievalSettings(): Promise<{
  status: boolean
  data?: RetrievalSettings
  message?: string
}> {
  const { data } = await djangoClient.get("/knowledge-search/settings/")
  return data
}

export async function saveRetrievalSettings(
  payload: Omit<RetrievalSettings, "configured" | "index_epoch" | "reindex_required">,
): Promise<{ status: boolean; data?: RetrievalSettings; message?: string }> {
  const { data } = await djangoClient.put("/knowledge-search/settings/", payload)
  return data
}

export async function queryKnowledge(payload: {
  question: string
  bases: string[]
}): Promise<{ status: boolean; data?: QueryResult; message?: string }> {
  const { data } = await djangoClient.post("/knowledge-search/query/", payload)
  return data
}

export async function fetchModelConfigs(modelKind = ""): Promise<{
  status: boolean
  data?: { configs?: ModelConfigOption[] }
  message?: string
}> {
  const { data } = await djangoClient.get<
    DjangoResponse<{
      rows?: Array<{
        id: number | null
        credential_name: string
        model_id: string
        model_kind: string
        base_url: string
        dimensions?: number | null
      }>
    }>
  >("/model-configs/api-credentials/merged/", {
    params: modelKind ? { model_kind: modelKind } : undefined,
  })
  const rows = data.data?.rows || []
  return {
    ...data,
    data: data.data
      ? {
          configs: rows
            .filter((row) => row.id !== null)
            .map((row) => ({
              id: row.id as number,
              provider: row.credential_name,
              source: row.credential_name,
              model_name: row.model_id,
              model_kind: row.model_kind,
              base_url: row.base_url,
              dimensions: row.dimensions ?? null,
            })),
        }
      : undefined,
  }
}
