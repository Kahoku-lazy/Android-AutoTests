import client, { type DjangoResponse } from "@/shared/api-client"
import type { DashboardRawData, ActivityItem } from "@/shared/types/dashboard"

export function fetchDashboardStats(etag?: string) {
  return client.get<DjangoResponse<DashboardRawData>>("/dashboard/stats/", {
    headers: etag ? { "If-None-Match": etag } : {},
    validateStatus: (status) => status === 304 || (status >= 200 && status < 300),
  })
}

export interface ActivityQuery {
  limit?: number
  offset?: number
}

export function fetchRecentActivities(params?: ActivityQuery) {
  return client.get<DjangoResponse<ActivityItem[]>>("/dashboard/activities/", {
    params: params ?? {},
  })
}
