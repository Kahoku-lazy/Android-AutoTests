<script setup lang="ts">
import { computed } from "vue"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"

const props = defineProps<{
  modelKind?: string
  provider?: string
  parameters: Record<string, unknown>
  inputTypes: string[] | null
  probing: boolean
  editingId: number | null
}>()

const emit = defineEmits<{
  "update:parameters": [value: Record<string, unknown>]
  "update:inputTypes": [value: string[] | null]
  "probe": []
}>()

function paramValue(key: string): number | null {
  const value = props.parameters?.[key]
  return typeof value === "number" ? value : null
}

function setParam(key: string, value: unknown): void {
  const next: Record<string, unknown> = { ...(props.parameters || {}) }
  if (value === null || value === undefined || value === "" || Number.isNaN(value)) {
    delete next[key]
  } else {
    next[key] = value
  }
  emit("update:parameters", next)
}

const thinkingEnabled = computed(() => props.parameters?.thinking_enable === true)

function setThinking(value: boolean): void {
  setParam("thinking_enable", value)
}

const imageCapability = computed({
  get: () => {
    const types = props.inputTypes
    if (types == null) return "auto"
    return types.some((item) => item.startsWith("image/")) ? "support" : "unsupported"
  },
  set: (mode: string) => {
    if (mode === "support") {
      const merged = [...(props.inputTypes || []), "text/plain", "image/png", "image/jpeg"]
      emit("update:inputTypes", Array.from(new Set(merged)))
    } else if (mode === "unsupported") {
      emit("update:inputTypes", ["text/plain"])
    } else {
      emit("update:inputTypes", null)
    }
  },
})

const PARAM_FIELDS = [
  { key: "temperature", label: "温度", min: 0, max: 2, step: 0.1, precision: 2 },
  { key: "top_p", label: "top_p", min: 0, max: 1, step: 0.05, precision: 2 },
  { key: "max_tokens", label: "最大输出 token", min: 1, step: 256, precision: 0 },
  { key: "top_k", label: "top_k（dashscope）", min: 1, step: 1, precision: 0 },
]
</script>

<template>
  <div v-if="modelKind === 'chat'" class="ops-sec">参数</div>
  <div v-if="modelKind === 'chat'" class="ops-field-grid">
    <label
      v-for="field in PARAM_FIELDS"
      v-show="field.key !== 'top_k' || provider === 'dashscope'"
      :key="field.key"
      class="sketch-field"
    >
      <span class="sketch-field__label">{{ field.label }}</span>
      <el-input-number
        :model-value="paramValue(field.key)"
        :min="field.min"
        :max="field.max"
        :step="field.step"
        :precision="field.precision"
        controls-position="right"
        @update:model-value="setParam(field.key, $event)"
      />
    </label>
  </div>
  <label v-if="modelKind === 'chat'" class="sketch-field">
    <span class="sketch-field__label">思考模式</span>
    <el-switch :model-value="thinkingEnabled" @update:model-value="setThinking" />
  </label>

  <div v-if="modelKind === 'chat'" class="ops-sec">能力</div>
  <div v-if="modelKind === 'chat'" class="ops-field-grid">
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
      <DoodleBtn tone="paper" :disabled="probing" @click="emit('probe')">
        {{ probing ? "探测中…" : "测试图片能力" }}
      </DoodleBtn>
    </label>
  </div>
</template>
