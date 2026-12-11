import djangoClient from "@/shared/api-client"
import type {
  TaskDeleteResponse,
  TaskDetailResponse,
  TaskListResponse,
  TaskStatsResponse,
  TaskSubmitResponse,
  WorkflowOption,
} from "@/shared/types/ai"

export async function fetchTaskReport(run: string, name: string): Promise<string> {
  const { data } = await djangoClient.get<{ status: boolean; data?: { content?: string } }>(
    `/ai/agent-reports/${encodeURIComponent(run)}/${encodeURIComponent(name)}/`,
  )
  return data.data?.content || ""
}

export async function listTasks(params?: {
  workflow_id?: number
  status?: string
}): Promise<TaskListResponse> {
  const { data } = await djangoClient.get<TaskListResponse>("/tasks/", { params })
  return data
}

export async function listWorkflowOptions(): Promise<WorkflowOption[]> {
  const { data } = await djangoClient.get<{
    status?: boolean
    data?: { workflows?: WorkflowOption[] }
  }>("/tasks/workflow-options/")
  return data.data?.workflows || []
}

export async function listAutomationProjects(): Promise<
  { id: number; name: string; rows: { id: string; title: string }[] }[]
> {
  const { data } = await djangoClient.get<{
    status?: boolean
    data?: { id: number; name: string; rows: { id: string; title: string }[] }[]
  }>("/cases/projects/automation/")
  return data.data || []
}

export async function runSopWorkflow(payload: {
  workflowId: number
  title: string
  caseIds?: string[]
  serial?: string
  material?: File | null
}): Promise<{ id: number; status: string; task_ids?: number[] }> {
  const body = new FormData()
  body.set("title", payload.title)
  body.set("workflow_id", String(payload.workflowId))
  body.set("case_source", "platform")
  if (payload.caseIds?.length) body.set("case_ids", JSON.stringify(payload.caseIds))
  if (payload.serial) body.set("device_serial", payload.serial)
  if (payload.material) body.set("material", payload.material)
  const { data } = await djangoClient.post<{
    status?: boolean
    data?: { id: number; status: string; task_ids?: number[] }
    message?: string
  }>("/tasks/submit/", body, { headers: { "Content-Type": "multipart/form-data" } })
  if (!data.data) throw data
  return data.data
}

export async function getTaskStats(): Promise<TaskStatsResponse> {
  const { data } = await djangoClient.get<TaskStatsResponse>("/tasks/stats/")
  return data
}

export async function deleteTask(taskId: number): Promise<TaskDeleteResponse> {
  const { data } = await djangoClient.post<TaskDeleteResponse>(`/tasks/${taskId}/delete/`)
  return data
}

export async function cancelTask(taskId: number): Promise<TaskSubmitResponse> {
  const { data } = await djangoClient.post<TaskSubmitResponse>(`/tasks/${taskId}/cancel/`)
  return data
}

export async function rerunTask(taskId: number): Promise<TaskSubmitResponse> {
  const { data } = await djangoClient.post<TaskSubmitResponse>(`/tasks/${taskId}/rerun/`)
  return data
}

export async function clearTasks(): Promise<TaskDeleteResponse & { data?: { deleted?: number } }> {
  const { data } = await djangoClient.post<TaskDeleteResponse & { data?: { deleted?: number } }>(
    "/tasks/clear/",
  )
  return data
}

export async function deleteTasks(
  ids: number[],
): Promise<TaskDeleteResponse & { data?: { deleted?: number; failed?: number } }> {
  const { data } = await djangoClient.post<
    TaskDeleteResponse & { data?: { deleted?: number; failed?: number } }
  >("/tasks/delete/", { ids })
  return data
}

export async function getTask(taskId: number): Promise<TaskDetailResponse> {
  const { data } = await djangoClient.get<TaskDetailResponse>(`/tasks/${taskId}/`)
  return data
}

export interface TaskMediaLink {
  url: string

  expires: number

  expires_at: string
}

export async function createTaskMediaLink(
  taskId: number,
  mediaId: number,
): Promise<{ status: boolean; message?: string; data?: TaskMediaLink }> {
  const { data } = await djangoClient.post<{
    status: boolean
    message?: string
    data?: TaskMediaLink
  }>(`/tasks/${taskId}/media/${mediaId}/link/`)
  return data
}

export async function getTaskMedia(taskId: number, mediaId: number): Promise<Blob> {
  const { data } = await djangoClient.get<Blob>(`/tasks/${taskId}/media/${mediaId}/`, {
    responseType: "blob",
  })
  return data
}
