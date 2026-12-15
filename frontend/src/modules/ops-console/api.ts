import client, { type DjangoResponse } from "@/shared/api-client"
import type {
  OpsModelConfig,
  OpsModelConfigInput,
  OpsModelCatalog,
  OpsModelDiscoverInput,
  OpsModelKind,
  OpsCredentialOption,
  OpsModelSource,
  OpsModelSourceInput,
  OpsBatchDisableResult,
  OpsPurgeResult,
  OpsUser,
  OpsUserListParams,
  OpsUserPage,
} from "./types"

export function listOpsUsers(
  params: OpsUserListParams,
): Promise<{ data: DjangoResponse<OpsUserPage> }> {
  return client.get("/ops/users/", { params })
}

export function setOpsUserActive(
  userId: number,
  active: boolean,
): Promise<{ data: DjangoResponse<{ user: OpsUser }> }> {
  return client.post(`/ops/users/${userId}/${active ? "enable" : "disable"}/`)
}

export function setOpsUserOperator(
  userId: number,
  enabled: boolean,
): Promise<{ data: DjangoResponse<{ user: OpsUser }> }> {
  return client.post(`/ops/users/${userId}/${enabled ? "grant-operator" : "revoke-operator"}/`)
}

export function listModelConfigs(): Promise<{
  data: DjangoResponse<{ configs: OpsModelConfig[] }>
}> {
  return client.get("/model-configs/")
}

export function listModelSources(): Promise<{
  data: DjangoResponse<{ sources: OpsModelSource[] }>
}> {
  return client.get("/model-configs/sources/")
}

export function createModelSource(
  payload: OpsModelSourceInput,
): Promise<{ data: DjangoResponse<OpsModelSource> }> {
  return client.post("/model-configs/sources/", payload)
}

export function updateModelSource(
  sourceId: number,
  payload: Partial<OpsModelSourceInput>,
): Promise<{ data: DjangoResponse<OpsModelSource> }> {
  return client.patch(`/model-configs/sources/${sourceId}/`, payload)
}

export function deleteModelSource(
  sourceId: number,
): Promise<{ data: DjangoResponse<Record<string, never>> }> {
  return client.delete(`/model-configs/sources/${sourceId}/`)
}

export function listCredentialOptions(): Promise<{
  data: DjangoResponse<{ credentials: OpsCredentialOption[] }>
}> {
  return client.get("/model-configs/credentials/")
}

export function getModelCatalog(
  source: string,
  modelKind: OpsModelKind,
): Promise<{ data: DjangoResponse<OpsModelCatalog> }> {
  return client.get("/model-configs/catalog/", {
    params: { source, model_kind: modelKind },
  })
}

export function discoverModelNames(payload: OpsModelDiscoverInput): Promise<{
  data: DjangoResponse<{ models: string[]; source: string; reason: string }>
}> {
  return client.post("/model-configs/discover/", payload)
}

export function createModelConfig(
  payload: OpsModelConfigInput,
): Promise<{ data: DjangoResponse<OpsModelConfig> }> {
  return client.post("/model-configs/", payload)
}

export function updateModelConfig(
  configId: number,
  payload: Partial<OpsModelConfigInput>,
): Promise<{ data: DjangoResponse<OpsModelConfig> }> {
  return client.patch(`/model-configs/${configId}/`, payload)
}

export function deleteModelConfig(
  configId: number,
): Promise<{ data: DjangoResponse<Record<string, never>> }> {
  return client.delete(`/model-configs/${configId}/`)
}

export function probeModelImage(
  configId: number,
): Promise<{ data: DjangoResponse<{ input_types: string[] }> }> {
  return client.post(`/model-configs/${configId}/probe-image/`)
}

export function disableOpsUsers(
  userIds: number[],
): Promise<{ data: DjangoResponse<OpsBatchDisableResult> }> {
  return client.post("/ops/users/disable/", { user_ids: userIds })
}

export function purgeOpsUsers(
  userIds: number[],
): Promise<{ data: DjangoResponse<OpsPurgeResult> }> {
  return client.post("/ops/users/purge/", { user_ids: userIds })
}

export function resetOpsUserPassword(
  userId: number,
): Promise<{ data: DjangoResponse<{ username: string; password: string }> }> {
  return client.post(`/ops/users/${userId}/reset-password/`)
}
