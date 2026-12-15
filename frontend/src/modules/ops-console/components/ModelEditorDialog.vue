<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { ElMessage } from "element-plus"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import FormDialog from "@/shared/components/patterns/FormDialog.vue"
import { formatApiError } from "@/shared/api-client"
import {
  createModelConfig,
  getModelCatalog,
  listModelSources,
  probeModelImage,
  updateModelConfig,
} from "../api"
import {
  defaultSourceForKind,
  normalizeSource,
  OPS_DEFAULT_MODEL_KIND,
  OPS_MODEL_KIND_OPTIONS,
  OPS_OMNI_VOICES,
  OPS_TTS_VOICES,
  sourcesForKind,
} from "../constants"
import type {
  OpsModelCatalog,
  OpsModelConfig,
  OpsModelConfigInput,
  OpsModelKind,
  OpsModelSource,
} from "../types"
import { useModelNameDraft } from "../composables/useModelNameDraft"
import ModelCapabilityFields from "./ModelCapabilityFields.vue"
import ParamFieldActions from "./ParamFieldActions.vue"
import ModelParamsPanel from "./ModelParamsPanel.vue"

const props = defineProps<{ modelValue: boolean; config: OpsModelConfig | null }>()

const emit = defineEmits<{
  "update:modelValue": [value: boolean]
  "saved": []
}>()

const open = computed({
  get: () => props.modelValue,
  set: (value: boolean) => emit("update:modelValue", value),
})

const editingId = computed(() => props.config?.id ?? null)
const title = computed(() => (editingId.value == null ? "新建模型" : "编辑模型"))

const saving = ref(false)
const sources = ref<OpsModelSource[]>([])
const sourcesLoading = ref(false)
const catalog = ref<OpsModelCatalog | null>(null)
const catalogLoading = ref(false)
let catalogSeq = 0
let lastAppliedName = ""
let needsDefaults = false

function schemaDefaults(
  schema: Record<string, unknown> | null | undefined,
): Record<string, unknown> {
  const properties = schema && typeof schema === "object" ? schema.properties : null
  if (!properties || typeof properties !== "object") return {}
  const defaults: Record<string, unknown> = {}
  for (const [key, raw] of Object.entries(properties as Record<string, unknown>)) {
    if (!raw || typeof raw !== "object") continue
    const value = (raw as Record<string, unknown>).default
    if (value === undefined || value === null) continue
    defaults[key] = Array.isArray(value) ? [...value] : value
  }
  return defaults
}

function blankForm(): OpsModelConfigInput {
  return {
    source: defaultSourceForKind(sources.value, OPS_DEFAULT_MODEL_KIND),
    model_kind: OPS_DEFAULT_MODEL_KIND,
    model_class: "",
    parameters: {},
    input_types: null,
    context_size: null,
    voice: "",
    dimensions: null,
    model_name: "",
  }
}

const form = ref<OpsModelConfigInput>(blankForm())
const sourceOptions = computed(() => sourcesForKind(sources.value, form.value.model_kind))
const modelClassOptions = computed(() => catalog.value?.model_classes || [])
const selectedClass = computed(
  () => modelClassOptions.value.find((item) => item.model_class === form.value.model_class) || null,
)

async function loadSources(): Promise<void> {
  sourcesLoading.value = true
  try {
    const { data } = await listModelSources()
    if (!data.status || !data.data) throw data
    sources.value = data.data.sources || []
  } catch (e) {
    sources.value = []
    ElMessage.error(formatApiError(e as never, "厂商列表加载失败"))
  } finally {
    sourcesLoading.value = false
  }
}

async function loadCatalog(): Promise<void> {
  const seq = ++catalogSeq
  const source = form.value.source
  if (!source) {
    catalog.value = null
    return
  }
  catalogLoading.value = true
  try {
    const { data } = await getModelCatalog(source, form.value.model_kind || "chat")
    if (seq !== catalogSeq) return
    if (!data.status || !data.data) throw data
    catalog.value = data.data
    const classes = data.data.model_classes || []
    const names = classes.map((item) => item.model_class)
    if (!form.value.model_class || !names.includes(form.value.model_class)) {
      form.value.model_class = names[0] || ""
    }
    if (needsDefaults) {
      applyDefaultsForSelection()
      needsDefaults = false
    }
  } catch (e) {
    if (seq !== catalogSeq) return
    catalog.value = null
    ElMessage.error(formatApiError(e as never, "模型目录加载失败"))
  } finally {
    if (seq === catalogSeq) catalogLoading.value = false
  }
}

const probing = ref(false)

async function probeImage(): Promise<void> {
  const targetId = editingId.value
  if (targetId == null) {
    ElMessage.warning("先保存模型再探测")
    return
  }
  probing.value = true
  try {
    const { data } = await probeModelImage(targetId)
    if (editingId.value !== targetId || !open.value) return
    if (!data.status || !data.data) throw data
    form.value.input_types = data.data.input_types
    ElMessage.success("端点支持图片，已回填能力")
  } catch (e) {
    ElMessage.error(formatApiError(e as never, "探测失败，该端点可能不支持图片"))
  } finally {
    probing.value = false
  }
}

const {
  rows: nameRows,
  loading: loadingNames,
  hint: discoverHint,
  single: singleModelName,
  reset: resetNameRows,
  add: addNameRow,
  remove: removeNameRow,
  names: namesInForm,
  discover: loadNames,
} = useModelNameDraft(form, catalog)

const primaryName = computed(() =>
  form.value.model_kind === "chat" ? nameRows.value[0]?.value || "" : singleModelName.value || "",
)

const selectedCard = computed(
  () => selectedClass.value?.models.find((item) => item.name === primaryName.value) || null,
)

const parameterSchema = computed(() => {
  const cardSchema = selectedCard.value?.parameter_schema
  if (cardSchema && Object.keys(cardSchema).length) return cardSchema
  return selectedClass.value?.default_parameter_schema || {}
})

const defaultContextSize = computed(
  () => selectedCard.value?.context_size ?? selectedClass.value?.models[0]?.context_size ?? null,
)

function applyDefaultsForSelection(): void {
  const card = selectedCard.value
  if (card) {
    form.value.context_size = card.context_size ?? null
    form.value.input_types = card.input_types?.length ? [...card.input_types] : null
    form.value.parameters = schemaDefaults(card.parameter_schema)
    if (form.value.model_kind === "embedding" && card.dimensions) {
      form.value.dimensions = card.dimensions
    }
    return
  }
  form.value.parameters = schemaDefaults(selectedClass.value?.default_parameter_schema)
  form.value.context_size = selectedClass.value?.models[0]?.context_size ?? null
  form.value.input_types = null
}

function resetContextSize(): void {
  form.value.context_size = defaultContextSize.value
}

watch(primaryName, (name) => {
  if (!name || name === lastAppliedName) return
  lastAppliedName = name
  const card = selectedClass.value?.models.find((item) => item.name === name)
  if (!card) return
  needsDefaults = false
  applyDefaultsForSelection()
})

watch(
  () => [form.value.source, form.value.model_kind],
  () => {
    void loadCatalog()
  },
)

function onKindChange(kind: OpsModelKind): void {
  form.value.model_kind = kind
  form.value.source = normalizeSource(sources.value, kind, form.value.source)
  form.value.model_class = ""
  form.value.parameters = {}
  form.value.input_types = null
  form.value.context_size = null
  needsDefaults = true
}

function onModelClassChange(modelClass: string): void {
  form.value.model_class = modelClass
  form.value.parameters = {}
  form.value.input_types = null
  form.value.context_size = null
  needsDefaults = false
  applyDefaultsForSelection()
}

function reset(): void {
  const row = props.config
  if (!row) {
    form.value = blankForm()
    resetNameRows([""])
    discoverHint.value = ""
    lastAppliedName = ""
    needsDefaults = true
    void loadCatalog()
    return
  }
  const kind = row.model_kind || OPS_DEFAULT_MODEL_KIND
  form.value = {
    source: normalizeSource(sources.value, kind, row.source),
    model_kind: kind,
    model_class: row.model_class || "",
    parameters: { ...(row.parameters || {}) },
    input_types: row.input_types ?? null,
    context_size: row.context_size ?? null,
    voice: row.voice || "",
    dimensions: row.dimensions ?? null,
    model_name: row.model_name,
  }
  resetNameRows([row.model_name])
  discoverHint.value = ""
  lastAppliedName = row.model_name
  needsDefaults = false
  void loadCatalog()
}

watch(
  () => props.modelValue,
  async (value) => {
    if (!value) return
    await loadSources()
    reset()
  },
  { immediate: true },
)

watch(
  () => props.config,
  () => {
    if (props.modelValue) reset()
  },
)

async function save(): Promise<void> {
  if (!form.value.source) {
    ElMessage.error("请先选择厂商")
    return
  }
  if (form.value.model_kind === "embedding" && !(Number(form.value.dimensions) > 0)) {
    ElMessage.error("向量维度必须是正整数")
    return
  }
  const names = namesInForm()
  if (!names.length) {
    ElMessage.warning("请填写至少一个模型名称")
    return
  }
  saving.value = true
  try {
    if (editingId.value != null) {
      const { data } = await updateModelConfig(editingId.value, {
        ...form.value,
        model_name: names[0],
      })
      if (!data.status) throw data
      for (const name of names.slice(1)) {
        const created = await createModelConfig({ ...form.value, model_name: name })
        if (!created.data.status) throw created.data
      }
    } else {
      for (const name of names) {
        const { data } = await createModelConfig({ ...form.value, model_name: name })
        if (!data.status) throw data
      }
    }
    open.value = false
    ElMessage.success(names.length > 1 ? `已保存 ${names.length} 个模型` : "已保存")
    emit("saved")
  } catch (e) {
    ElMessage.error(formatApiError(e as never, "保存失败"))
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <FormDialog
    v-model="open"
    :title="title"
    submit-text="保存"
    size="wide"
    :submitting="saving"
    @submit="save"
  >
    <div class="sketch-kit">
      <div class="sketch-form">
        <div class="ops-sec">模型</div>

        <div class="ops-field-grid">
          <label class="sketch-field">
            <span class="sketch-field__label">模型类型</span>
            <el-select :model-value="form.model_kind" @update:model-value="onKindChange">
              <el-option
                v-for="item in OPS_MODEL_KIND_OPTIONS"
                :key="item.value"
                :label="item.label"
                :value="item.value"
              />
            </el-select>
          </label>
          <label class="sketch-field">
            <span class="sketch-field__label">厂商</span>
            <el-select v-model="form.source" :loading="sourcesLoading">
              <el-option
                v-for="item in sourceOptions"
                :key="item.name"
                :label="item.name"
                :value="item.name"
              />
            </el-select>
          </label>
        </div>

        <div class="sketch-field">
          <span class="sketch-field__label">
            模型名称
            <DoodleBtn
              v-if="form.model_kind === 'chat'"
              tone="paper"
              :disabled="loadingNames"
              @click="loadNames"
            >
              {{ loadingNames ? "加载中" : "加载模型" }}
            </DoodleBtn>
          </span>
          <div class="sketch-names">
            <template v-if="form.model_kind === 'chat'">
              <div v-for="(row, index) in nameRows" :key="row.key" class="sketch-names__row">
                <el-input v-model="row.value" />
                <DoodleBtn tone="danger" aria-label="删除" @click="removeNameRow(index)">
                  ✕
                </DoodleBtn>
              </div>
              <p v-if="!nameRows.length" class="sketch-names__hint">
                还没有模型名称，点「+ 添加一行」开始。
              </p>
              <div class="sketch-names__foot">
                <DoodleBtn tone="paper" @click="addNameRow">+ 添加一行</DoodleBtn>
                <span v-if="discoverHint" class="sketch-names__hint">{{ discoverHint }}</span>
              </div>
            </template>
            <el-input v-else v-model="singleModelName" />
          </div>
        </div>

        <div class="ops-field-grid">
          <label class="sketch-field">
            <span class="sketch-field__label">模型类</span>
            <el-select
              :model-value="form.model_class"
              :loading="catalogLoading"
              @update:model-value="onModelClassChange"
            >
              <el-option
                v-for="item in modelClassOptions"
                :key="item.model_class"
                :label="item.model_class"
                :value="item.model_class"
              />
            </el-select>
          </label>
          <label class="sketch-field">
            <span class="sketch-field__label">
              <span class="param-field__label">
                上下文窗口
                <ParamFieldActions
                  help="模型可接收的最大上下文 token 数。"
                  field-label="上下文窗口"
                  @reset="resetContextSize"
                />
              </span>
            </span>
            <el-input-number
              :model-value="form.context_size ?? undefined"
              :min="1"
              :step="1024"
              controls-position="right"
              @update:model-value="form.context_size = $event ?? null"
            />
          </label>
        </div>

        <ModelCapabilityFields
          :input-types="form.input_types ?? null"
          :probing="probing"
          :editing-id="editingId"
          @update:input-types="(value) => (form.input_types = value)"
          @probe="probeImage"
        />

        <template v-if="form.model_kind !== 'chat'">
          <div class="ops-sec">{{ form.model_kind === "embedding" ? "向量" : "语音" }}</div>
          <label v-if="form.model_kind === 'embedding'" class="sketch-field">
            <span class="sketch-field__label">向量维度</span>
            <el-input v-model.number="form.dimensions" placeholder="例如 1024" />
          </label>
          <label v-else-if="form.model_kind !== 'asr'" class="sketch-field">
            <span class="sketch-field__label">音色</span>
            <el-select v-model="form.voice" filterable allow-create placeholder="选择或手填音色">
              <el-option
                v-for="voice in form.model_kind === 'realtime' ? OPS_OMNI_VOICES : OPS_TTS_VOICES"
                :key="voice"
                :label="voice"
                :value="voice"
              />
            </el-select>
          </label>
          <p v-else class="sketch-names__hint">语音识别不需要音色</p>
        </template>

        <ModelParamsPanel
          :model-kind="form.model_kind"
          :schema="parameterSchema"
          :parameters="form.parameters || {}"
          @update:parameters="(value) => (form.parameters = value)"
        />
      </div>
    </div>
  </FormDialog>
</template>

<style src="./ModelEditorDialog.style.css" scoped></style>
