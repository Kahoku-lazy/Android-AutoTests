import { computed, ref, watch, type Ref } from "vue"
import { ElMessage } from "element-plus"
import { formatApiError } from "@/shared/api-client"
import { discoverModelNames } from "../api"
import type { OpsModelCatalog, OpsModelConfigInput } from "../types"

export interface NameRow {
  key: number
  value: string
}

export function useModelNameDraft(
  form: Ref<OpsModelConfigInput>,
  catalog?: Ref<OpsModelCatalog | null>,
) {
  const rows = ref<NameRow[]>([])
  const loading = ref(false)
  const hint = ref("")

  let seq = 0

  function makeRow(value: string): NameRow {
    seq += 1
    return { key: seq, value }
  }

  function reset(names: string[]): void {
    rows.value = (names.length ? names : [""]).map(makeRow)
  }

  function add(): void {
    rows.value.push(makeRow(""))
  }

  function remove(index: number): void {
    if (index < 0 || index >= rows.value.length) return
    rows.value.splice(index, 1)
  }

  const single = computed({
    get: () => rows.value[0]?.value ?? "",
    set: (value: string) => {
      if (rows.value.length) rows.value[0].value = value
      else rows.value = [makeRow(value)]
    },
  })

  function names(): string[] {
    const picked = form.value.model_kind === "chat" ? rows.value : rows.value.slice(0, 1)
    const seen: string[] = []
    for (const row of picked) {
      const name = row.value.trim()
      if (name && !seen.includes(name)) seen.push(name)
    }
    return seen
  }

  async function discover(): Promise<void> {
    if (!form.value.source) {
      hint.value = "请先选择厂商"
      ElMessage.error(hint.value)
      return
    }
    loading.value = true
    hint.value = ""
    try {
      const { data } = await discoverModelNames({ source: form.value.source })
      if (!data.status || !data.data) throw data
      const remote = data.data.models || []
      if (remote.length) {
        reset(remote)
        hint.value = `已从端点加载 ${remote.length} 个模型，可逐行删掉不需要的`
        ElMessage.success(hint.value)
        return
      }
      fallbackToCards(data.data.reason || "远端模型列表为空")
    } catch (e) {
      fallbackToCards(formatApiError(e as never, "模型加载失败"))
    } finally {
      loading.value = false
    }
  }

  function fallbackToCards(reason: string): void {
    if (catalog?.value?.credential_type === "openai_credential") {
      hint.value = `${reason}，请手动填写模型名`
      ElMessage.warning(hint.value)
      return
    }
    const classes = catalog?.value?.model_classes || []
    const target = classes.find((item) => item.model_class === form.value.model_class) || classes[0]
    if (!target) {
      hint.value = `${reason}，请手动填写模型名`
      ElMessage.warning(hint.value)
      return
    }
    if (!form.value.model_class) form.value.model_class = target.model_class
    const found = target.models.map((item) => item.name).filter(Boolean)
    if (found.length) {
      reset(found)
      hint.value = `${reason}，已改用模型卡片名称`
      ElMessage.warning(hint.value)
      return
    }
    hint.value = `${reason}，模型卡片为空，可手工填写模型名`
    ElMessage.warning(hint.value)
  }

  watch(
    () => form.value.model_kind,
    (kind) => {
      if (kind !== "chat" && rows.value.length > 1) rows.value = rows.value.slice(0, 1)
    },
  )

  return { rows, loading, hint, single, reset, add, remove, names, discover }
}
