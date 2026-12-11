import client, { type DjangoResponse } from "@/shared/api-client"
import type { BugClearResult, BugListData, BugStatus, BugSyncResult, BugTicket } from "./types"

export interface BugListParams {
  category?: string
  status?: string
  keyword?: string
}

export function listBugs(
  params: BugListParams = {},
): Promise<{ data: DjangoResponse<BugListData> }> {
  return client.get("/bugs/", { params })
}

export function getBug(bugId: number): Promise<{ data: DjangoResponse<BugTicket> }> {
  return client.get(`/bugs/${bugId}/`)
}

export function updateBugStatus(
  bugId: number,
  status: BugStatus,
): Promise<{ data: DjangoResponse<BugTicket> }> {
  return client.patch(`/bugs/${bugId}/`, { status })
}

export interface BugBatchStatusResult {
  updated: number
  status: BugStatus
}

export function batchUpdateBugStatus(
  ids: number[],
  status: BugStatus,
): Promise<{ data: DjangoResponse<BugBatchStatusResult> }> {
  return client.post("/bugs/batch-status/", { ids, status })
}

export function syncBugs(): Promise<{ data: DjangoResponse<BugSyncResult> }> {
  return client.post("/bugs/sync/")
}

export function clearBugs(): Promise<{ data: DjangoResponse<BugClearResult> }> {
  return client.post("/bugs/clear/")
}
