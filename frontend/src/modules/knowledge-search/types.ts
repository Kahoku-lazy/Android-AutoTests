export interface KnowledgeModuleRow {
  id: number
  name: string
  description: string
  data_dir: string
  enabled: boolean
  created_at: string
  updated_at: string
}

export interface KnowledgeHit {
  base: string
  source: string
  text: string
  score: number
  chunk_index: number
  document_id: string
}

export type QueryResultStatus = "ok" | "no_hit" | "unavailable"

export interface QueryResult {
  result: QueryResultStatus
  hits: KnowledgeHit[]
  errors: string[]
}

export interface RetrievalSettings {
  configured: boolean
  embedding_model_id: number | null
  top_k: number
  score_threshold: number
  chunk_size: number
  chunk_overlap: number
  index_epoch: number
  reindex_required: boolean
}

export interface ModulePayload {
  name: string
  description: string
  data_dir: string
  enabled?: boolean
}

export interface IndexOutcome {
  ok: boolean
  error: string
  reindexed: number
}

export interface ModelConfigOption {
  id: number
  provider: string
  source?: string
  model_name: string
  model_kind?: string
  base_url: string
  dimensions?: number | null
}
