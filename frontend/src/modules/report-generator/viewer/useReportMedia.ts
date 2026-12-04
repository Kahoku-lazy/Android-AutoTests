import { onUnmounted, reactive } from "vue"
import client from "@/shared/api-client"
import { reportMediaPath } from "../api"

export function useReportMedia(run: () => string, name: () => string) {
  const urls = reactive<Record<string, string>>({})
  const failed = reactive<Record<string, boolean>>({})
  const pending = new Set<string>()

  async function load(key: string) {
    try {
      const response = await client.get(reportMediaPath(run(), name(), key), {
        responseType: "blob",
      })
      urls[key] = URL.createObjectURL(response.data as Blob)
    } catch {
      failed[key] = true
    } finally {
      pending.delete(key)
    }
  }

  function urlFor(key: string): string {
    if (urls[key]) return urls[key]
    if (!failed[key] && !pending.has(key)) {
      pending.add(key)
      void load(key)
    }
    return ""
  }

  onUnmounted(() => {
    Object.values(urls).forEach((url) => URL.revokeObjectURL(url))
  })

  return { urlFor, failed }
}
