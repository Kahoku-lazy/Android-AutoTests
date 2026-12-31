import { computed, ref, watch } from "vue"
import { ElMessage } from "element-plus"
import { formatApiError } from "@/shared/api-client"
import { createApiCredential, discoverApiModels } from "../api"
import type { OpsApiModelInfo, OpsApiProtocol } from "../types"

interface ModelCredentialDialogProps {
  modelValue: boolean
}

type ModelCredentialDialogEmit = {
  (event: "update:modelValue", value: boolean): void
  (event: "saved"): void
}

export const API_PROTOCOL_OPTIONS: Array<{ value: OpsApiProtocol; label: string }> = [
  { value: "openai_compatible", label: "OpenAI 兼容" },
  { value: "dashscope", label: "DashScope" },
  { value: "deepseek", label: "DeepSeek" },
  { value: "anthropic", label: "Anthropic" },
  { value: "gemini", label: "Gemini" },
  { value: "ollama", label: "Ollama" },
]

const DEFAULT_PROTOCOL: OpsApiProtocol = "openai_compatible"

function normalizeModels(raw: unknown[]): OpsApiModelInfo[] {
  return raw
    .map((item) => {
      const row = (item || {}) as Partial<OpsApiModelInfo>
      return {
        id: row.id,
        model_id: String(row.model_id || "").trim(),
        display_name: String(row.display_name || "").trim(),
        owned_by: String(row.owned_by || "").trim(),
        model_kind: String(row.model_kind || "").trim(),
        model_class: String(row.model_class || "").trim(),
        metadata:
          row.metadata && typeof row.metadata === "object"
            ? (row.metadata as Record<string, unknown>)
            : {},
        fetched_at: row.fetched_at,
      }
    })
    .filter((item) => Boolean(item.model_id))
}

export function useModelCredentialDialog(
  props: ModelCredentialDialogProps,
  emit: ModelCredentialDialogEmit,
) {
  const open = computed({
    get: () => props.modelValue,
    set: (value: boolean) => emit("update:modelValue", value),
  })

  const name = ref("")
  const apiProtocol = ref<OpsApiProtocol>(DEFAULT_PROTOCOL)
  const baseUrl = ref("")
  const apiKey = ref("")
  const models = ref<OpsApiModelInfo[]>([])
  const loaded = ref(false)
  const loadingModels = ref(false)
  const saving = ref(false)
  const loadError = ref("")
  let loadSeq = 0

  const keyRequired = computed(() => apiProtocol.value !== "ollama")

  function invalidateLoaded(): void {
    loadSeq += 1
    models.value = []
    loaded.value = false
    loadingModels.value = false
    loadError.value = ""
  }

  function resetForm(): void {
    loadSeq += 1
    name.value = ""
    apiProtocol.value = DEFAULT_PROTOCOL
    baseUrl.value = ""
    apiKey.value = ""
    models.value = []
    loaded.value = false
    loadingModels.value = false
    saving.value = false
    loadError.value = ""
  }

  watch(
    () => props.modelValue,
    (value) => {
      if (value) resetForm()
    },
    { immediate: true },
  )

  watch(
    [apiProtocol, baseUrl, apiKey],
    () => {
      if (props.modelValue) invalidateLoaded()
    },
    { flush: "sync" },
  )

  function validateConnection(): boolean {
    if (!baseUrl.value.trim()) {
      ElMessage.warning("请先填写 API 地址")
      return false
    }
    if (keyRequired.value && !apiKey.value.trim()) {
      ElMessage.warning("请先填写 API 密钥")
      return false
    }
    return true
  }

  async function loadModels(): Promise<void> {
    if (loadingModels.value || saving.value) return
    if (!validateConnection()) return
    const seq = ++loadSeq
    models.value = []
    loaded.value = false
    loadError.value = ""
    loadingModels.value = true
    try {
      const { data } = await discoverApiModels({
        api_protocol: apiProtocol.value,
        base_url: baseUrl.value.trim(),
        api_key: apiKey.value.trim(),
      })
      if (seq !== loadSeq) return
      if (!data.status || !data.data) throw data
      const list = Array.isArray(data.data.models) ? normalizeModels(data.data.models) : []
      models.value = list
      loaded.value = true
      ElMessage.success(`已加载 ${list.length} 个模型`)
    } catch (e) {
      if (seq !== loadSeq) return
      loadError.value = formatApiError(e as never, "加载模型失败")
      ElMessage.error(loadError.value)
    } finally {
      if (seq === loadSeq) loadingModels.value = false
    }
  }

  async function save(): Promise<void> {
    if (saving.value || loadingModels.value) return
    const trimmedName = name.value.trim()
    if (!trimmedName) {
      ElMessage.warning("请填写配置名称")
      return
    }
    if (trimmedName.length > 64) {
      ElMessage.warning("配置名称不能超过 64 个字符")
      return
    }
    if (!validateConnection()) return
    if (!loaded.value) {
      ElMessage.warning("请先点击「加载模型」")
      return
    }
    saving.value = true
    try {
      const { data } = await createApiCredential({
        name: trimmedName,
        api_protocol: apiProtocol.value,
        base_url: baseUrl.value.trim(),
        api_key: apiKey.value.trim(),
        models: models.value,
      })
      if (!data.status || !data.data) throw data
      ElMessage.success(`已保存配置，共 ${data.data.count ?? models.value.length} 个模型`)
      emit("saved")
      open.value = false
    } catch (e) {
      ElMessage.error(formatApiError(e as never, "保存失败"))
    } finally {
      saving.value = false
    }
  }

  return {
    open,
    protocolOptions: API_PROTOCOL_OPTIONS,
    name,
    apiProtocol,
    baseUrl,
    apiKey,
    keyRequired,
    models,
    loaded,
    loadingModels,
    saving,
    loadError,
    loadModels,
    save,
  }
}
