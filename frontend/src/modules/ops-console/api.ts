import client, { type DjangoResponse } from "@/shared/api-client"
import type {
  OpsApiCredentialCreateInput,
  OpsApiCredentialCreateResult,
  OpsApiCredentialInput,
  OpsApiModelListResult,
  OpsCredentialModelRow,
  OpsCredentialModelClassificationUpdate,
  OpsCredentialModelDeleteResult,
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

export function discoverApiModels(payload: OpsApiCredentialInput): Promise<{
  data: DjangoResponse<OpsApiModelListResult>
}> {
  return client.post("/model-configs/api-credentials/discover/", payload)
}

export function createApiCredential(payload: OpsApiCredentialCreateInput): Promise<{
  data: DjangoResponse<OpsApiCredentialCreateResult>
}> {
  return client.post("/model-configs/api-credentials/", payload)
}

export function listCredentialModels(modelKind = ""): Promise<{
  data: DjangoResponse<{ count: number; rows: OpsCredentialModelRow[] }>
}> {
  return client.get("/model-configs/api-credentials/merged/", {
    params: modelKind ? { model_kind: modelKind } : undefined,
  })
}

export function updateCredentialModelClassification(
  modelId: number,
  payload: OpsCredentialModelClassificationUpdate,
): Promise<{
  data: DjangoResponse<{
    id: number
    credential_id: number
    model_id: string
    model_kind: string
    model_class: string
    dimensions?: number | null
    updated_at: string
  }>
}> {
  return client.patch(`/model-configs/api-credentials/models/${modelId}/`, payload)
}

export function deleteCredentialModel(modelId: number): Promise<{
  data: DjangoResponse<OpsCredentialModelDeleteResult>
}> {
  return client.delete(`/model-configs/api-credentials/models/${modelId}/`)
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
