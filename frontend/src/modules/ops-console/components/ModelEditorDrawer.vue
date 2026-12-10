<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { ElMessage } from "element-plus"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import DetailDrawer from "@/shared/components/patterns/DetailDrawer.vue"
import { formatApiError } from "@/shared/api-client"
import { createModelConfig, probeModelImage, updateModelConfig } from "../api"
import {
  defaultProviderForKind,
  keyForProvider,
  normalizeProvider,
  OPS_DEFAULT_MODEL_KIND,
  OPS_MODEL_KIND_OPTIONS,
  OPS_OMNI_VOICES,
  OPS_TTS_VOICES,
  providersForKind,
} from "../constants"
import type { OpsModelConfig, OpsModelConfigInput } from "../types"
import { useModelNameDraft } from "../composables/useModelNameDraft"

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

function blankForm(): OpsModelConfigInput {
  const provider = defaultProviderForKind(OPS_DEFAULT_MODEL_KIND)
  return {
    provider,
    model_kind: OPS_DEFAULT_MODEL_KIND,
    parameters: {},
    input_types: null,
    voice: "",
    dimensions: null,
    api_key_env: keyForProvider(provider),
    base_url: "",
    model_name: "",
  }
}

const form = ref<OpsModelConfigInput>(blankForm())
const providerOptions = computed(() => providersForKind(form.value.model_kind))

const probing = ref(false)

function paramValue(key: string): number | null {
  const value = form.value.parameters?.[key]
  return typeof value === "number" ? value : null
}

function setParam(key: string, value: unknown): void {
  const next: Record<string, unknown> = { ...(form.value.parameters || {}) }
  if (value === null || value === undefined || value === "" || Number.isNaN(value)) {
    delete next[key]
  } else {
    next[key] = value
  }
  form.value.parameters = next
}

const thinkingEnabled = computed(() => form.value.parameters?.thinking_enable === true)

function setThinking(value: boolean): void {
  setParam("thinking_enable", value ? true : null)
}

const imageCapability = computed({
  get: () => {
    const types = form.value.input_types
    if (types == null) return "auto"
    return types.some((item) => item.startsWith("image/")) ? "support" : "unsupported"
  },
  set: (mode: string) => {
    if (mode === "support") {
      form.value.input_types = ["text/plain", "image/png", "image/jpeg"]
    } else if (mode === "unsupported") {
      form.value.input_types = ["text/plain"]
    } else {
      form.value.input_types = null
    }
  },
})

async function probeImage(): Promise<void> {
  if (editingId.value == null) {
    ElMessage.warning("先保存模型再探测")
    return
  }
  probing.value = true
  try {
    const { data } = await probeModelImage(editingId.value)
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
  validUrl: validApiUrl,
  discover: loadNames,
} = useModelNameDraft(form)

watch(
  () => form.value.provider,
  (provider) => {
    const key = keyForProvider(provider)
    if (key) form.value.api_key_env = key
  },
)

watch(
  () => form.value.model_kind,
  (kind) => {
    form.value.provider = normalizeProvider(kind, form.value.provider)
  },
)

function reset(): void {
  const row = props.config
  if (!row) {
    form.value = blankForm()
    resetNameRows([""])
    discoverHint.value = ""
    return
  }
  const kind = row.model_kind || OPS_DEFAULT_MODEL_KIND
  const provider = normalizeProvider(kind, row.provider)
  form.value = {
    provider,
    model_kind: kind,
    parameters: { ...(row.parameters || {}) },
    input_types: row.input_types ?? null,
    voice: row.voice || "",
    dimensions: row.dimensions ?? null,
    api_key_env: keyForProvider(provider),
    base_url: row.base_url || "",
    model_name: row.model_name,
  }
  resetNameRows([row.model_name])
  discoverHint.value = ""
}

watch(
  () => props.modelValue,
  (value) => {
    if (value) reset()
  },
)

watch(
  () => props.config,
  () => {
    if (props.modelValue) reset()
  },
)

async function save(): Promise<void> {
  if (
    form.value.model_kind !== "tts" &&
    form.value.model_kind !== "embedding" &&
    !validApiUrl(form.value.base_url)
  ) {
    ElMessage.error(
      form.value.base_url.trim() ? "API 地址必须是 http 或 https 链接" : "API 地址不能为空",
    )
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
  <DetailDrawer v-model="open" :title="title" mode="edit">
    <div class="ops-drawer">
      <div class="ops-drawer__body sketch-kit">
        <div class="sketch-form">
          <label class="sketch-field">
            <span class="sketch-field__label">模型类型</span>
            <el-select v-model="form.model_kind">
              <el-option
                v-for="item in OPS_MODEL_KIND_OPTIONS"
                :key="item.value"
                :label="item.label"
                :value="item.value"
              />
            </el-select>
          </label>

          <div class="ops-sec">接入</div>

          <div class="ops-field-grid">
            <label class="sketch-field">
              <span class="sketch-field__label">厂商</span>
              <el-select v-model="form.provider">
                <el-option
                  v-for="item in providerOptions"
                  :key="item.value"
                  :label="item.label"
                  :value="item.value"
                />
              </el-select>
            </label>
          </div>

          <label class="sketch-field">
            <span class="sketch-field__label">密钥环境变量</span>
            <el-input :model-value="form.api_key_env" disabled />
          </label>

          <label
            v-if="form.model_kind !== 'tts' && form.model_kind !== 'embedding'"
            class="sketch-field"
          >
            <span class="sketch-field__label">API 地址</span>
            <el-input
              v-model="form.base_url"
              :placeholder="
                form.model_kind === 'realtime'
                  ? '必填，例如 wss://dashscope.aliyuncs.com/api-ws/v1/realtime'
                  : '必填，例如 https://api.deepseek.com'
              "
            />
          </label>

          <div class="ops-sec">模型</div>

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
                  <DoodleBtn tone="danger" @click="removeNameRow(index)">删除</DoodleBtn>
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

          <template v-if="form.model_kind === 'chat'">
            <div class="ops-sec">参数</div>
            <div class="ops-field-grid">
              <label class="sketch-field">
                <span class="sketch-field__label">温度</span>
                <el-input-number
                  :model-value="paramValue('temperature')"
                  :min="0"
                  :max="2"
                  :step="0.1"
                  :precision="2"
                  controls-position="right"
                  @update:model-value="setParam('temperature', $event)"
                />
              </label>
              <label class="sketch-field">
                <span class="sketch-field__label">top_p</span>
                <el-input-number
                  :model-value="paramValue('top_p')"
                  :min="0"
                  :max="1"
                  :step="0.05"
                  :precision="2"
                  controls-position="right"
                  @update:model-value="setParam('top_p', $event)"
                />
              </label>
              <label class="sketch-field">
                <span class="sketch-field__label">最大输出 token</span>
                <el-input-number
                  :model-value="paramValue('max_tokens')"
                  :min="1"
                  :step="256"
                  controls-position="right"
                  @update:model-value="setParam('max_tokens', $event)"
                />
              </label>
              <label class="sketch-field">
                <span class="sketch-field__label">top_k（dashscope）</span>
                <el-input-number
                  :model-value="paramValue('top_k')"
                  :min="1"
                  :step="1"
                  controls-position="right"
                  @update:model-value="setParam('top_k', $event)"
                />
              </label>
            </div>
            <label class="sketch-field">
              <span class="sketch-field__label">思考模式</span>
              <el-switch :model-value="thinkingEnabled" @update:model-value="setThinking" />
            </label>
          </template>

          <template v-if="form.model_kind !== 'chat'">
            <div class="ops-sec">{{ form.model_kind === "embedding" ? "向量" : "语音" }}</div>
            <label v-if="form.model_kind === 'embedding'" class="sketch-field">
              <span class="sketch-field__label">向量维度</span>
              <el-input v-model.number="form.dimensions" placeholder="例如 1024" />
            </label>
            <label v-else class="sketch-field">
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
          </template>

          <div class="ops-sec">能力</div>
          <div class="ops-field-grid">
            <label class="sketch-field">
              <span class="sketch-field__label">图片能力</span>
              <el-select v-model="imageCapability">
                <el-option value="auto" label="自动（按模型卡片）" />
                <el-option value="support" label="支持图片" />
                <el-option value="unsupported" label="纯文本" />
              </el-select>
            </label>
            <label v-if="editingId != null" class="sketch-field">
              <span class="sketch-field__label">探测端点</span>
              <DoodleBtn tone="paper" :disabled="probing" @click="probeImage">
                {{ probing ? "探测中…" : "测试图片能力" }}
              </DoodleBtn>
            </label>
          </div>
        </div>
      </div>
    </div>

    <template #footer>
      <div class="ops-drawer__foot">
        <span class="ops-hint">保存后仅超级管理员可用</span>
        <button type="button" class="control-key" @click="open = false">取消</button>
        <button type="button" class="control-key" :disabled="saving" @click="save">保存</button>
      </div>
    </template>
  </DetailDrawer>
</template>

<style scoped>
.sketch-names {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-sm);
}
.sketch-names__row {
  display: flex;
  align-items: stretch;
  gap: var(--app-space-sm);
}
.sketch-names__row :deep(.el-input) {
  flex: 1 1 auto;
  min-width: 0;
}
.sketch-names__foot {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--app-space-sm);
  margin-bottom: var(--app-space-xs);
}
.sketch-names__hint {
  margin: 0;
  font-size: var(--app-size-xs);
  color: var(--app-text-secondary);
}

.ops-drawer {
  display: flex;
  flex-direction: column;
}

.ops-drawer__body {
  padding-bottom: var(--app-space-md);
}

.ops-sec {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  margin-top: var(--app-space-xs);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-tertiary);
}

.ops-sec::after {
  content: "";
  flex: 1 1 auto;
  border-top: var(--stroke-hairline) solid var(--app-border-subtle);
}

.ops-field-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--app-space-md);
}

.ops-drawer__foot {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
}

.ops-drawer__foot .control-key {
  flex: 0 0 auto;
}

.ops-drawer__foot .ops-hint {
  margin-right: auto;
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-secondary);
}

.ops-drawer :deep(.sketch-field),
.ops-drawer :deep(.sketch-field__label) {
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-secondary);
}

.ops-drawer .ops-hint,
.ops-drawer :deep(.sketch-names__hint) {
  font-weight: var(--app-font-weight-regular);
}

.ops-drawer :deep(.el-input__inner),
.ops-drawer :deep(.el-select__wrapper),
.ops-drawer :deep(.el-select__placeholder),
.ops-drawer :deep(.el-select__input) {
  font-size: var(--app-size-xs);
}

.ops-drawer :deep(.el-input.is-disabled .el-input__wrapper),
.ops-drawer :deep(.el-select__wrapper.is-disabled) {
  background: var(--comp-control-bg-disabled) !important;
}
</style>
