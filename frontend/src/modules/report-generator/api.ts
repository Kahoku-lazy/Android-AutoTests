import client, { type DjangoResponse } from "@/shared/api-client"
import type {
  ReportDeleteItem,
  ReportDeleteResult,
  ReportDocumentData,
  ReportListData,
  ReportPart,
} from "./types"

export interface ReportListParams {
  source?: string
  keyword?: string
  start_date?: string
  end_date?: string
}

export function listReports(
  params: ReportListParams = {},
): Promise<{ data: DjangoResponse<ReportListData> }> {
  return client.get("/reports/", { params })
}

export interface ReportDocumentParams {
  cursor?: string
  limit?: string
}

export function fetchReportDocument<T extends ReportDocumentData = ReportDocumentData>(
  run: string,
  name: string,
  part: ReportPart = "meta",
  params: ReportDocumentParams = {},
): Promise<{ data: DjangoResponse<T> }> {
  return client.get(`/reports/${encodeURIComponent(run)}/${encodeURIComponent(name)}/document/`, {
    params: { part, ...params },
  })
}

export function reportMediaPath(run: string, name: string, key: string): string {
  const segment = encodeURIComponent(key)
  return `/reports/${encodeURIComponent(run)}/${encodeURIComponent(name)}/media/${segment}/`
}

export function deleteReports(
  items: ReportDeleteItem[],
): Promise<{ data: DjangoResponse<ReportDeleteResult> }> {
  return client.post("/reports/delete/", { items })
}

export function clearReports(): Promise<{ data: DjangoResponse<ReportDeleteResult> }> {
  return client.post("/reports/clear/")
}
