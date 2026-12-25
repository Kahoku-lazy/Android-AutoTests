import { computed, ref, watch } from "vue"
import { ElMessage } from "element-plus"
import { formatApiError } from "@/shared/api-client"
import { createQuickModelConfig, discoverQuickModels, updateQuickModelConfig } from "../api"
import type { OpsModelConfig, OpsQuickModelCandidate, OpsQuickModelKind } from "../types"

interface ModelQuickDialogProps {
  modelValue: boolean
  config?: OpsModelConfig | null
}

type ModelQuickDialogEmit = {
  (event: "update:modelValue", value: boolean): void
  (event: "saved"): void
}

export function useModelQuickDialog(props: ModelQuickDialogProps, emit: ModelQuickDialogEmit) {
  const open = computed({
    get: () => props.modelValue,
    set: (value: boolean) => emit("update:modelValue", value),
  })

  const KIND_TABS: { key: OpsQuickModelKind; label: string }[] = [
    { key: "chat", label: "聊天" },
    { key: "embedding", label: "向量" },
  ]

  const QUICK_PROTOCOLS: Record<OpsQuickModelKind, { type: string; label: string }[]> = {
    chat: [
      { type: "openai_credential", label: "OpenAI 兼容" },
      { type: "dashscope_credential", label: "DashScope" },
      { type: "deepseek_credential", label: "DeepSeek" },
    ],
    embedding: [
      { type: "openai_credential", label: "OpenAI 兼容" },
      { type: "dashscope_credential", label: "DashScope" },
    ],
  }

  const FORMATTER_OPTIONS = [
    { value: "DeepSeekMultiAgentFormatter", label: "DeepSeek" },
    { value: "OpenAIGatewayFormatter", label: "自定义 OpenAI" },
    { value: "DashScopeMultiAgentFormatter", label: "DashScope" },
  ]
  const DEFAULT_FORMATTER_BY_CREDENTIAL: Record<string, string> = {
    deepseek_credential: "DeepSeekMultiAgentFormatter",
    openai_credential: "OpenAIGatewayFormatter",
    dashscope_credential: "DashScopeMultiAgentFormatter",
  }
  const DEFAULT_FORMATTER_BY_MODEL_CLASS: Record<string, string> = {
    deepseek_chat: "DeepSeekMultiAgentFormatter",
    openai_chat: "OpenAIGatewayFormatter",
    dashscope_chat: "DashScopeMultiAgentFormatter",
  }

  const KIND_LEAD: Record<OpsQuickModelKind, string> = {
    chat: "连接兼容所选协议的聊天模型接口，填写 API 地址、API 密钥并选择模型。",
    embedding: "连接向量模型接口，填写 API 地址、API 密钥并选择模型；选择后请确认必填的向量维度。",
  }

  const selectedKind = ref<OpsQuickModelKind>("chat")
  const credentialType = ref("")
  const formatter = ref("")
  const providerId = ref("")
  const baseUrl = ref("")
  const apiKey = ref("")
  const candidates = ref<OpsQuickModelCandidate[]>([])
  const selectedNames = ref<string[]>([])
  const singleName = ref("")
  const editModelName = ref("")
  const manualNames = ref<string[]>([])
  const dimensions = ref("")
  const imageSupport = ref<Record<string, boolean>>({})
  const extraInputTypes = ref<string[]>([])
  const loaded = ref(false)
  const discoverNotice = ref("")
  const discovering = ref(false)
  const saving = ref(false)
  let discoverSeq = 0
  let resettingForm = false

  const isEdit = computed(() => props.config?.id != null)
  const isMulti = computed(() => selectedKind.value === "chat" && !isEdit.value)

  function providerFromCredential(type: string): string {
    const suffix = "_credential"
    return type.endsWith(suffix) ? type.slice(0, -suffix.length) : type
  }

  function defaultFormatterForCredential(type: string): string {
    return DEFAULT_FORMATTER_BY_CREDENTIAL[type] || ""
  }

  function initialFormatter(row: OpsModelConfig): string {
    if (row.formatter) return row.formatter
    return DEFAULT_FORMATTER_BY_MODEL_CLASS[row.model_class || ""] || ""
  }

  function readConnectionUrl(row: OpsModelConfig): string {
    const connection = row.connection || {}
    for (const key of ["base_url", "api_host", "host"]) {
      const value = connection[key]
      if (typeof value === "string" && value) return value
    }
    return ""
  }

  function supportsImageFor(name: string): boolean {
    return Boolean(imageSupport.value[name.trim()])
  }

  function setImageSupport(name: string, enabled: boolean | string | number): void {
    const key = name.trim()
    if (!key) return
    const next = { ...imageSupport.value }
    if (enabled) next[key] = true
    else delete next[key]
    imageSupport.value = next
  }

  function inputTypesFor(name: string): string[] {
    const types = ["text/plain"]
    if (supportsImageFor(name)) types.push("image/*")
    if (isEdit.value) {
      for (const type of extraInputTypes.value) {
        if (!types.includes(type)) types.push(type)
      }
    }
    return types
  }

  const currentCredentials = computed(() => QUICK_PROTOCOLS[selectedKind.value])

  const chosenNames = computed(() => {
    if (isEdit.value) {
      const name = editModelName.value.trim()
      return name ? [name] : []
    }
    const picked = isMulti.value
      ? [...selectedNames.value]
      : singleName.value
        ? [singleName.value]
        : []
    const manual = manualNames.value.map((name) => name.trim()).filter(Boolean)
    return Array.from(new Set([...picked, ...manual]))
  })

  const primaryName = computed(() => chosenNames.value[0] || "")
  const radioName = computed({
    get: () => (isEdit.value ? editModelName.value : singleName.value),
    set: (value: string) => {
      if (isEdit.value) editModelName.value = value
      else singleName.value = value
    },
  })

  const modelHint = computed(() => {
    if (discoverNotice.value) return discoverNotice.value
    if (isEdit.value && !loaded.value) {
      return "可直接修改模型名称；如需重新拉取清单，请填写 API 密钥后点「获取可用模型」。"
    }
    if (!loaded.value) {
      return "填写 API 地址与 API 密钥后，点「获取可用模型」拉取清单；也可以手动添加模型。"
    }
    return `已加载 ${candidates.value.length} 个候选模型，可选择或继续手动添加。`
  })

  function clearResults(): void {
    discoverSeq += 1
    candidates.value = []
    selectedNames.value = []
    singleName.value = ""
    manualNames.value = []
    if (!isEdit.value) dimensions.value = ""
    loaded.value = false
    discoverNotice.value = ""
    discovering.value = false
  }

  function resetForm(): void {
    const row = props.config ?? null
    resettingForm = true
    selectedKind.value = row?.model_kind === "embedding" ? "embedding" : "chat"
    candidates.value = []
    selectedNames.value = []
    singleName.value = ""
    manualNames.value = []
    loaded.value = false
    discoverNotice.value = ""
    credentialType.value = row
      ? row.credential_type || (row.provider ? `${row.provider}_credential` : "")
      : ""
    formatter.value = row && row.model_kind !== "embedding" ? initialFormatter(row) : ""
    providerId.value = row ? row.provider || providerFromCredential(credentialType.value) : ""
    baseUrl.value = row ? row.base_url || readConnectionUrl(row) : ""
    apiKey.value = ""
    dimensions.value = row?.dimensions != null ? String(row.dimensions) : ""
    const savedInputTypes = (row?.input_types || []).map((type) =>
      String(type).toLowerCase().startsWith("image/") ? "image/*" : type,
    )
    const normalizedInputTypes = savedInputTypes.length
      ? Array.from(new Set(savedInputTypes))
      : ["text/plain"]
    imageSupport.value = {}
    if (row && normalizedInputTypes.includes("image/*")) {
      const key = String(row.model_name || "").trim()
      if (key) imageSupport.value[key] = true
    }
    extraInputTypes.value = normalizedInputTypes.filter(
      (type) => type !== "text/plain" && type !== "image/*",
    )
    editModelName.value = row?.model_name || ""
    saving.value = false
    discovering.value = false
    discoverSeq += 1
    resettingForm = false
  }

  function pickAvailableCredential(): void {
    if (currentCredentials.value.some((item) => item.type === credentialType.value)) return
    credentialType.value = currentCredentials.value[0]?.type || ""
    if (selectedKind.value === "chat" && !formatter.value) {
      formatter.value = defaultFormatterForCredential(credentialType.value)
    }
  }

  function onKindChange(kind: string): void {
    if (isEdit.value) return
    const next = kind as OpsQuickModelKind
    if (next === selectedKind.value) return
    selectedKind.value = next
    clearResults()
    if (!isEdit.value) {
      imageSupport.value = {}
      extraInputTypes.value = []
    }
    pickAvailableCredential()
    formatter.value = next === "chat" ? defaultFormatterForCredential(credentialType.value) : ""
  }

  function onCredentialChange(): void {
    clearResults()
    if (selectedKind.value === "chat") {
      formatter.value = defaultFormatterForCredential(credentialType.value)
    }
  }

  async function discoverModels(): Promise<void> {
    if (!credentialType.value) {
      ElMessage.warning("请先选择 API 协议")
      return
    }
    if (!baseUrl.value.trim()) {
      ElMessage.warning("请先填写 API 地址")
      return
    }
    if (!apiKey.value.trim()) {
      ElMessage.warning("请先填写 API 密钥")
      return
    }
    const preservedDimensions = dimensions.value
    const preservedManual = [...manualNames.value]
    clearResults()
    manualNames.value = preservedManual
    dimensions.value = preservedDimensions
    const seq = ++discoverSeq
    discovering.value = true
    try {
      const { data } = await discoverQuickModels({
        credential_type: credentialType.value,
        base_url: baseUrl.value.trim(),
        api_key: apiKey.value,
        model_kind: selectedKind.value,
      })
      if (seq !== discoverSeq) return
      if (!data.status || !data.data) throw data
      const items = data.data.items?.length
        ? data.data.items
        : (data.data.models || []).map((name) => ({ name }))
      candidates.value = items.filter((item) => Boolean(item.name))
      loaded.value = true
      discoverNotice.value = data.data.reason || ""
      if (!candidates.value.length && discoverNotice.value) {
        ElMessage.warning(discoverNotice.value)
      }
      if (!isEdit.value && selectedKind.value === "embedding") {
        const manualName = manualNames.value.find((item) => item.trim())?.trim() || ""
        const matched = candidates.value.find((item) => item.name === manualName)
        if (matched?.dimensions != null) dimensions.value = String(matched.dimensions)
      }
    } catch (e) {
      if (seq !== discoverSeq) return
      loaded.value = true
      discoverNotice.value = formatApiError(e as never, "模型加载失败")
      ElMessage.error(discoverNotice.value)
    } finally {
      if (seq === discoverSeq) discovering.value = false
    }
  }

  function addManual(): void {
    if (isMulti.value) {
      manualNames.value.push("")
      return
    }
    if (singleName.value) {
      singleName.value = ""
      if (selectedKind.value === "embedding") dimensions.value = ""
    }
    if (!manualNames.value.length) manualNames.value = [""]
  }

  function removeManual(index: number): void {
    manualNames.value.splice(index, 1)
  }

  function applyCandidateDimension(name: string): void {
    if (selectedKind.value !== "embedding" || !name) return
    const item = candidates.value.find((candidate) => candidate.name === name)
    if (item?.dimensions != null) {
      dimensions.value = String(item.dimensions)
      return
    }
    if (isEdit.value && name === props.config?.model_name && props.config?.dimensions != null) {
      dimensions.value = String(props.config.dimensions)
      return
    }
    if (item) dimensions.value = ""
  }

  watch(
    singleName,
    (name) => {
      if (!name) {
        if (!isEdit.value && !manualNames.value.some((item) => item.trim())) {
          applyCandidateDimension("")
        }
        return
      }
      manualNames.value = []
      applyCandidateDimension(name)
    },
    { flush: "sync" },
  )

  watch(
    manualNames,
    (names) => {
      if (isMulti.value || selectedKind.value !== "embedding") return
      const name = names.find((item) => item.trim())?.trim() || ""
      if (!name) {
        if (!isEdit.value && !singleName.value) applyCandidateDimension("")
        return
      }
      applyCandidateDimension(name)
    },
    { deep: true, flush: "sync" },
  )

  watch(
    editModelName,
    (name) => {
      if (!isEdit.value || !name) return
      applyCandidateDimension(name)
    },
    { flush: "sync" },
  )

  watch(
    credentialType,
    (next, prev) => {
      if (resettingForm || !next) return
      const previousDerived = providerFromCredential(prev || "")
      if (!providerId.value || (previousDerived && providerId.value === previousDerived)) {
        providerId.value = providerFromCredential(next)
      }
    },
    { flush: "sync" },
  )

  function openForm(): void {
    resetForm()
    if (!isEdit.value) pickAvailableCredential()
  }

  watch(
    () => [props.modelValue, props.config] as const,
    ([value]) => {
      if (value) openForm()
    },
    { immediate: true },
  )

  async function save(): Promise<void> {
    const names = chosenNames.value
    if (!names.length) {
      ElMessage.warning(
        isEdit.value ? "请填写模型名称" : "请先获取并选择模型，或点「添加模型」填写模型 ID",
      )
      return
    }
    if (!credentialType.value) {
      ElMessage.warning("请先选择 API 协议")
      return
    }
    const provider = providerId.value.trim()
    if (!provider) {
      ElMessage.warning("请填写厂商名称")
      return
    }
    if (provider.length > 32 || /\s/.test(provider) || provider.includes("#")) {
      ElMessage.warning("厂商名称不能超过 32 个字符，且不能包含空白或 #")
      return
    }
    const originalAddress =
      isEdit.value && props.config ? readConnectionUrl(props.config).trim() : ""
    const protocolChanged =
      isEdit.value && props.config
        ? credentialType.value !== (props.config.credential_type || "")
        : false
    const addressChanged = baseUrl.value.trim() !== originalAddress
    if (!baseUrl.value.trim() && (!isEdit.value || protocolChanged || addressChanged)) {
      ElMessage.warning("请先填写 API 地址")
      return
    }
    if ((!isEdit.value || protocolChanged) && !apiKey.value.trim()) {
      ElMessage.warning(isEdit.value ? "切换 API 协议时请填写新的 API 密钥" : "请先填写 API 密钥")
      return
    }
    const dimensionValue = Number(dimensions.value)
    if (
      selectedKind.value === "embedding" &&
      (!Number.isInteger(dimensionValue) || dimensionValue <= 0)
    ) {
      ElMessage.warning("向量维度必填，且必须是正整数")
      return
    }
    saving.value = true
    try {
      if (isEdit.value && props.config) {
        const { data } = await updateQuickModelConfig(props.config.id, {
          provider,
          credential_type: credentialType.value,
          base_url: baseUrl.value.trim(),
          api_key: apiKey.value,
          model_kind: selectedKind.value,
          model_name: names[0],
          input_types: inputTypesFor(names[0]),
          formatter: formatter.value,
          dimensions: selectedKind.value === "embedding" ? dimensionValue : null,
        })
        if (!data.status) throw data
        open.value = false
        ElMessage.success("模型已更新")
        emit("saved")
        return
      }
      const modelInputTypes = Object.fromEntries(names.map((name) => [name, inputTypesFor(name)]))
      const { data } = await createQuickModelConfig({
        provider,
        credential_type: credentialType.value,
        base_url: baseUrl.value.trim(),
        api_key: apiKey.value,
        model_kind: selectedKind.value,
        model_names: names,
        model_input_types: modelInputTypes,
        formatter: formatter.value,
        dimensions: selectedKind.value === "embedding" ? dimensionValue : null,
      })
      if (!data.status || !data.data) throw data
      open.value = false
      ElMessage.success(`已创建 ${data.data.configs.length} 个模型`)
      emit("saved")
    } catch (e) {
      ElMessage.error(formatApiError(e as never, isEdit.value ? "更新失败" : "创建失败"))
    } finally {
      saving.value = false
    }
  }

  return {
    open,
    isEdit,
    saving,
    save,
    KIND_TABS,
    selectedKind,
    onKindChange,
    KIND_LEAD,
    providerId,
    credentialType,
    onCredentialChange,
    currentCredentials,
    formatter,
    FORMATTER_OPTIONS,
    baseUrl,
    apiKey,
    discovering,
    discoverModels,
    modelHint,
    editModelName,
    candidates,
    isMulti,
    selectedNames,
    radioName,
    loaded,
    discoverNotice,
    dimensions,
    supportsImageFor,
    setImageSupport,
    manualNames,
    removeManual,
    addManual,
  }
}
