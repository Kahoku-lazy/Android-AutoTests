<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { ElMessage } from "element-plus"
import FormDialog from "@/shared/components/patterns/FormDialog.vue"
import { formatApiError } from "@/shared/api-client"
import { createModelSource, listCredentialOptions, updateModelSource } from "../api"
import type {
  OpsCredentialField,
  OpsCredentialOption,
  OpsModelSource,
  OpsModelSourceInput,
} from "../types"

const props = defineProps<{
  modelValue: boolean
  source: OpsModelSource | null
}>()

const emit = defineEmits<{
  "update:modelValue": [value: boolean]
  "saved": []
}>()

const open = computed({
  get: () => props.modelValue,
  set: (value: boolean) => emit("update:modelValue", value),
})

const title = computed(() => (props.source ? "编辑厂商" : "新增厂商"))
const credentials = ref<OpsCredentialOption[]>([])
const saving = ref(false)
const loading = ref(false)

interface SourceForm {
  name: string
  credential_type: string
  api_key_env: string
  connection: Record<string, unknown>
}

function blankForm(): SourceForm {
  return {
    name: "",
    credential_type: credentials.value[0]?.type || "",
    api_key_env: "",
    connection: {},
  }
}

const form = ref<SourceForm>(blankForm())
const selectedCredential = computed(
  () => credentials.value.find((item) => item.type === form.value.credential_type) || null,
)
const credentialFields = computed<OpsCredentialField[]>(
  () => selectedCredential.value?.fields || [],
)

async function loadCredentials(): Promise<void> {
  loading.value = true
  try {
    const { data } = await listCredentialOptions()
    if (!data.status || !data.data) throw data
    credentials.value = data.data.credentials || []
  } catch (e) {
    ElMessage.error(formatApiError(e as never, "凭证类型加载失败"))
  } finally {
    loading.value = false
  }
}

function resetForm(): void {
  const source = props.source
  if (source) {
    form.value = {
      name: source.name,
      credential_type: source.credential_type,
      api_key_env: source.api_key_env || "",
      connection: { ...(source.connection || {}) },
    }
    return
  }
  form.value = blankForm()
}

function connectionValue(name: string): string {
  const value = form.value.connection?.[name]
  return value === null || value === undefined ? "" : String(value)
}

function setConnection(name: string, value: string): void {
  const next = { ...(form.value.connection || {}) }
  if (value === "") delete next[name]
  else next[name] = value
  form.value.connection = next
}

function onCredentialChange(type: string): void {
  form.value = {
    name: form.value.name,
    credential_type: type,
    api_key_env: "",
    connection: {},
  }
}

async function save(): Promise<void> {
  if (!form.value.name.trim()) {
    ElMessage.warning("请填写厂商名称")
    return
  }
  if (!form.value.credential_type) {
    ElMessage.warning("请选择凭证类型")
    return
  }
  if (selectedCredential.value?.api_key_required && !form.value.api_key_env.trim()) {
    ElMessage.warning("请填写密钥环境变量名")
    return
  }
  const payload: OpsModelSourceInput = {
    name: form.value.name.trim(),
    credential_type: form.value.credential_type,
    api_key_env: form.value.api_key_env.trim(),
    connection: { ...(form.value.connection || {}) },
  }
  saving.value = true
  try {
    if (props.source) {
      const { data } = await updateModelSource(props.source.id, payload)
      if (!data.status) throw data
    } else {
      const { data } = await createModelSource(payload)
      if (!data.status) throw data
    }
    ElMessage.success("厂商已保存")
    open.value = false
    emit("saved")
  } catch (e) {
    ElMessage.error(formatApiError(e as never, "厂商保存失败"))
  } finally {
    saving.value = false
  }
}

watch(
  () => props.modelValue,
  async (value) => {
    if (!value) return
    await loadCredentials()
    resetForm()
  },
)
</script>

<template>
  <FormDialog
    v-model="open"
    :title="title"
    submit-text="保存"
    :submitting="saving || loading"
    @submit="save"
  >
    <div class="sketch-kit">
      <div class="sketch-form">
        <label class="sketch-field">
          <span class="sketch-field__label required-field__label">
            厂商名称
            <span class="required-mark" aria-hidden="true">※</span>
          </span>
          <el-input v-model="form.name" placeholder="例如 TESTLLM" />
        </label>
        <label class="sketch-field">
          <span class="sketch-field__label">凭证类型</span>
          <el-select :model-value="form.credential_type" @update:model-value="onCredentialChange">
            <el-option
              v-for="item in credentials"
              :key="item.type"
              :label="`${item.label}（${item.type}）`"
              :value="item.type"
            />
          </el-select>
        </label>
        <label class="sketch-field">
          <span class="sketch-field__label required-field__label">
            密钥环境变量名
            <span
              v-if="selectedCredential?.api_key_required"
              class="required-mark"
              aria-hidden="true"
            >
              ※
            </span>
          </span>
          <el-input v-model="form.api_key_env" placeholder="例如 OPENAI_API_KEY" />
        </label>
        <label v-for="field in credentialFields" :key="field.name" class="sketch-field">
          <span class="sketch-field__label">{{ field.label }}</span>
          <el-input
            :model-value="connectionValue(field.name)"
            :placeholder="field.description || field.name"
            @update:model-value="setConnection(field.name, $event)"
          />
        </label>
        <p class="source-hint">密钥只从环境变量读取，不保存明文。</p>
      </div>
    </div>
  </FormDialog>
</template>

<style scoped>
.source-hint {
  margin: 0;
  font-size: var(--app-size-xs);
  color: var(--app-text-secondary);
}

.required-mark {
  margin-left: auto;
  color: var(--app-status-danger-text);
  font-size: var(--app-size-sm);
  font-weight: var(--app-font-weight-heavy);
  line-height: var(--app-line-height-flat);
}

.required-field__label {
  width: 100%;
}
</style>
