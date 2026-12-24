import client, { type DjangoResponse } from "@/shared/api-client"
import type {
  OpsModelConfig,
  OpsModelCatalog,
  OpsCredentialOption,
  OpsBatchDisableResult,
  OpsPurgeResult,
  OpsQuickDiscoverInput,
  OpsQuickDiscoverResult,
  OpsQuickModelCreateInput,
  OpsQuickModelCreateResult,
  OpsQuickModelKind,
  OpsQuickModelUpdateInput,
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

export function listCredentialOptions(): Promise<{
  data: DjangoResponse<{ credentials: OpsCredentialOption[] }>
}> {
  return client.get("/model-configs/credentials/")
}

export function getQuickModelCatalog(
  credentialType: string,
  modelKind: OpsQuickModelKind,
  modelClass?: string,
): Promise<{ data: DjangoResponse<OpsModelCatalog> }> {
  return client.get("/model-configs/catalog/", {
    params: {
      credential_type: credentialType,
      model_kind: modelKind,
      ...(modelClass ? { model_class: modelClass } : {}),
    },
  })
}

export function discoverQuickModels(payload: OpsQuickDiscoverInput): Promise<{
  data: DjangoResponse<OpsQuickDiscoverResult>
}> {
  return client.post("/model-configs/discover/", payload)
}

export function createQuickModelConfig(payload: OpsQuickModelCreateInput): Promise<{
  data: DjangoResponse<OpsQuickModelCreateResult>
}> {
  return client.post("/model-configs/quick-create/", payload)
}

export function updateQuickModelConfig(
  configId: number,
  payload: OpsQuickModelUpdateInput,
): Promise<{ data: DjangoResponse<OpsModelConfig> }> {
  return client.patch(`/model-configs/${configId}/quick-update/`, payload)
}

export function deleteModelConfig(
  configId: number,
): Promise<{ data: DjangoResponse<Record<string, never>> }> {
  return client.delete(`/model-configs/${configId}/`)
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
