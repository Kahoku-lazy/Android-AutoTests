import { computed, ref, watch } from "vue"
import { ElMessage } from "element-plus"
import { formatApiError } from "@/shared/api-client"
import {
  createQuickModelConfig,
  discoverQuickModels,
  getQuickModelCatalog,
  listCredentialOptions,
  updateQuickModelConfig,
} from "../api"
import type {
  OpsCredentialOption,
  OpsModelCatalog,
  OpsModelConfig,
  OpsQuickModelCandidate,
  OpsQuickModelKind,
} from "../types"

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

  const QUICK_CREDENTIAL_TYPES: Record<OpsQuickModelKind, string[]> = {
    chat: ["deepseek_credential", "dashscope_credential", "openai_credential"],
    embedding: ["dashscope_credential", "openai_credential"],
  }

  const QUICK_CREDENTIAL_LABELS: Record<string, string> = {
    deepseek_credential: "DeepSeek",
    dashscope_credential: "DashScope",
    openai_credential: "OpenAI 兼容",
  }

  const KIND_LEAD: Record<OpsQuickModelKind, string> = {
    chat: "连接兼容所选协议的聊天模型接口，填写 API 地址、API 密钥并选择模型。",
    embedding: "连接向量模型接口，填写 API 地址、API 密钥并选择模型；选择后请确认必填的向量维度。",
  }

  const ADVANCED_HINT: Record<OpsQuickModelKind, string> = {
    chat: "以下为当前模型在 AgentScope 中可配置的 Parameters；留空沿用默认值。",
    embedding: "以下为当前向量模型在 AgentScope 中可配置的 Parameters；向量维度在模型区必填。",
  }

  const credentials = ref<OpsCredentialOption[]>([])
  const credentialsLoading = ref(false)
  const selectedKind = ref<OpsQuickModelKind>("chat")
  const credentialType = ref("")
  const providerId = ref("")
  const baseUrl = ref("")
  const apiKey = ref("")
  const candidates = ref<OpsQuickModelCandidate[]>([])
  const selectedNames = ref<string[]>([])
  const singleName = ref("")
  const editModelName = ref("")
  const manualNames = ref<string[]>([])
  const dimensions = ref("")
  const inputTypes = ref<string[]>(["text/plain"])
  const loaded = ref(false)
  const discoverNotice = ref("")
  const discovering = ref(false)
  const saving = ref(false)
  const parameters = ref<Record<string, unknown>>({})
  const catalog = ref<OpsModelCatalog | null>(null)
  const catalogLoading = ref(false)
  const catalogNotice = ref("")
  const catalogVersion = ref(0)
  let catalogSeq = 0
  let discoverSeq = 0
  let resettingForm = false

  const isEdit = computed(() => props.config?.id != null)
  const isMulti = computed(() => selectedKind.value === "chat" && !isEdit.value)

  function providerFromCredential(type: string): string {
    const suffix = "_credential"
    return type.endsWith(suffix) ? type.slice(0, -suffix.length) : type
  }

  function readConnectionUrl(row: OpsModelConfig): string {
    const connection = row.connection || {}
    for (const key of ["base_url", "api_host", "host"]) {
      const value = connection[key]
      if (typeof value === "string" && value) return value
    }
    return ""
  }

  const currentCredentials = computed(() => {
    const base = credentials.value.filter(
      (item) =>
        QUICK_CREDENTIAL_TYPES[selectedKind.value].includes(item.type) &&
        (Array.isArray(item.kinds) ? item.kinds.includes(selectedKind.value) : true),
    )
    if (!isEdit.value || !credentialType.value) return base
    if (base.some((item) => item.type === credentialType.value)) return base
    const current = credentials.value.find((item) => item.type === credentialType.value)
    return current ? [...base, current] : base
  })
  const currentCredential = computed(
    () => credentials.value.find((item) => item.type === credentialType.value) || null,
  )
  const apiKeyRequired = computed(() => currentCredential.value?.api_key_required !== false)
  const addressesRequired = computed(() =>
    (currentCredential.value?.fields || []).some((field) =>
      ["base_url", "api_host", "host"].includes(field.name),
    ),
  )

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

  const selectedClass = computed(() => {
    return catalog.value?.model_classes?.[0] || null
  })

  const selectedCard = computed(() => {
    const name = primaryName.value
    if (!name || !selectedClass.value) return null
    return (selectedClass.value.models || []).find((model) => model.name === name) || null
  })

  const parameterSchema = computed<Record<string, unknown> | null>(() => {
    const cardSchema = selectedCard.value?.parameter_schema
    if (cardSchema && Object.keys(cardSchema).length) return cardSchema
    return selectedClass.value?.default_parameter_schema || null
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

  function credentialLabel(item: OpsCredentialOption): string {
    return QUICK_CREDENTIAL_LABELS[item.type] || item.label
  }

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
    providerId.value = row ? row.provider || providerFromCredential(credentialType.value) : ""
    baseUrl.value = row ? row.base_url || readConnectionUrl(row) : ""
    apiKey.value = ""
    parameters.value = row ? { ...(row.parameters || {}) } : {}
    dimensions.value = row?.dimensions != null ? String(row.dimensions) : ""
    const savedInputTypes = (row?.input_types || []).map((type) =>
      String(type).toLowerCase().startsWith("image/") ? "image/*" : type,
    )
    inputTypes.value = savedInputTypes.length
      ? Array.from(new Set(savedInputTypes))
      : ["text/plain"]
    editModelName.value = row?.model_name || ""
    saving.value = false
    discovering.value = false
    catalog.value = null
    catalogLoading.value = false
    catalogNotice.value = ""
    catalogVersion.value += 1
    discoverSeq += 1
    resettingForm = false
  }

  function pickAvailableCredential(): void {
    if (currentCredentials.value.some((item) => item.type === credentialType.value)) return
    credentialType.value = currentCredentials.value[0]?.type || ""
  }

  function onKindChange(kind: string): void {
    if (isEdit.value) return
    const next = kind as OpsQuickModelKind
    if (next === selectedKind.value) return
    selectedKind.value = next
    clearResults()
    parameters.value = {}
    if (!isEdit.value) inputTypes.value = ["text/plain"]
    pickAvailableCredential()
  }

  function onCredentialChange(): void {
    clearResults()
    parameters.value = {}
  }

  async function loadCredentials(): Promise<void> {
    credentialsLoading.value = true
    try {
      const { data } = await listCredentialOptions()
      if (!data.status || !data.data) throw data
      credentials.value = data.data.credentials || []
    } catch (e) {
      credentials.value = []
      ElMessage.error(formatApiError(e as never, "凭证目录加载失败"))
    } finally {
      credentialsLoading.value = false
    }
    if (!isEdit.value || !credentialType.value) pickAvailableCredential()
  }

  async function loadCatalog(): Promise<void> {
    const seq = ++catalogSeq
    const credential = credentialType.value
    catalogNotice.value = ""
    if (!credential) {
      catalog.value = null
      catalogLoading.value = false
      return
    }
    const requestedClass =
      isEdit.value && props.config && credential === props.config.credential_type
        ? props.config.model_class || ""
        : ""
    catalogLoading.value = true
    try {
      const { data } = await getQuickModelCatalog(
        credential,
        selectedKind.value,
        requestedClass || undefined,
      )
      if (seq !== catalogSeq) return
      if (!data.status || !data.data) throw data
      catalog.value = data.data
    } catch (e) {
      let error: unknown = e
      if (seq !== catalogSeq) return
      if (requestedClass) {
        try {
          const fallback = await getQuickModelCatalog(credential, selectedKind.value)
          if (seq !== catalogSeq) return
          if (fallback.data.status && fallback.data.data) {
            catalog.value = fallback.data.data
            return
          }
        } catch (fallbackError) {
          if (seq !== catalogSeq) return
          error = fallbackError
        }
      }
      catalog.value = null
      catalogNotice.value = formatApiError(error as never, "模型参数目录加载失败")
    } finally {
      if (seq === catalogSeq) catalogLoading.value = false
    }
  }

  async function discoverModels(): Promise<void> {
    if (!credentialType.value) {
      ElMessage.warning("请先选择 API 协议")
      return
    }
    if (addressesRequired.value && !baseUrl.value.trim()) {
      ElMessage.warning("请先填写 API 地址")
      return
    }
    if (apiKeyRequired.value && !apiKey.value.trim()) {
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

  watch([credentialType, selectedKind, catalogVersion], () => {
    void loadCatalog()
  })

  watch(
    () => selectedClass.value?.model_class || "",
    (next, prev) => {
      if (prev && next && next !== prev) parameters.value = {}
    },
  )

  async function openForm(): Promise<void> {
    resetForm()
    await loadCredentials()
    if (!isEdit.value) pickAvailableCredential()
  }

  watch(
    () => [props.modelValue, props.config] as const,
    ([value]) => {
      if (value) void openForm()
    },
    { immediate: true },
  )

  function setParameters(value: Record<string, unknown>): void {
    parameters.value = value
  }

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
    if (
      addressesRequired.value &&
      !baseUrl.value.trim() &&
      (!isEdit.value || protocolChanged || addressChanged)
    ) {
      ElMessage.warning("请先填写 API 地址")
      return
    }
    if ((!isEdit.value || protocolChanged) && apiKeyRequired.value && !apiKey.value.trim()) {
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
    if (!inputTypes.value.length) {
      ElMessage.warning("请至少勾选一种支持的输入")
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
          input_types: [...inputTypes.value],
          parameters: { ...parameters.value },
          dimensions: selectedKind.value === "embedding" ? dimensionValue : null,
        })
        if (!data.status) throw data
        open.value = false
        ElMessage.success("模型已更新")
        emit("saved")
        return
      }
      const { data } = await createQuickModelConfig({
        provider,
        credential_type: credentialType.value,
        base_url: baseUrl.value.trim(),
        api_key: apiKey.value,
        model_kind: selectedKind.value,
        model_names: names,
        input_types: [...inputTypes.value],
        dimensions: selectedKind.value === "embedding" ? dimensionValue : null,
        parameters: { ...parameters.value },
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
    credentialsLoading,
    onCredentialChange,
    currentCredentials,
    credentialLabel,
    baseUrl,
    apiKey,
    apiKeyRequired,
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
    inputTypes,
    manualNames,
    removeManual,
    addManual,
    ADVANCED_HINT,
    catalogLoading,
    catalogNotice,
    parameterSchema,
    parameters,
    setParameters,
  }
}
