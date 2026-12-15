<script setup lang="ts">
import { computed } from "vue"
import type { PropType } from "vue"
import ParamFieldActions from "./ParamFieldActions.vue"

const props = defineProps({
  modelKind: { type: String, default: "chat" },
  schema: { type: Object as PropType<Record<string, unknown> | null>, default: null },
  parameters: { type: Object as PropType<Record<string, unknown>>, required: true },
})

const emit = defineEmits<{
  "update:parameters": [value: Record<string, unknown>]
}>()

interface SchemaField {
  key: string
  label: string
  description: string
  type: string
  options: unknown[]
  defaultValue: unknown
  minimum?: number
  maximum?: number
  step: number
  precision: number
}

function resolveType(prop: Record<string, unknown>): {
  type: string
  merged: Record<string, unknown>
} {
  const merged: Record<string, unknown> = { ...prop }
  let type = typeof prop.type === "string" ? prop.type : ""
  const variants = Array.isArray(prop.anyOf) ? prop.anyOf : []
  for (const item of variants) {
    if (!item || typeof item !== "object") continue
    const variant = item as Record<string, unknown>
    if (variant.type && variant.type !== "null") {
      type = String(variant.type)
      Object.assign(merged, { ...prop, ...variant })
    }
  }
  if (!type && Array.isArray(prop.enum)) type = "string"
  if (!type) type = "string"
  return { type, merged }
}

const fields = computed<SchemaField[]>(() => {
  const raw = props.schema
  if (!raw || typeof raw !== "object") return []
  const properties = raw.properties
  if (!properties || typeof properties !== "object") return []
  return Object.entries(properties as Record<string, Record<string, unknown>>).map(
    ([key, prop]) => {
      const { type, merged } = resolveType(prop || {})
      const options = Array.isArray(merged.enum) ? merged.enum : []
      const precision = type === "integer" ? 0 : 2
      return {
        key,
        label: String(merged.title || key),
        description: String(merged.description || ""),
        type,
        options,
        defaultValue: merged.default,
        minimum: typeof merged.minimum === "number" ? merged.minimum : undefined,
        maximum: typeof merged.maximum === "number" ? merged.maximum : undefined,
        step: type === "integer" ? 1 : 0.1,
        precision,
      }
    },
  )
})

const valueFields = computed(() => fields.value.filter((field) => field.type !== "boolean"))
const switchFields = computed(() => fields.value.filter((field) => field.type === "boolean"))

const FIELD_HELP: Record<string, string> = {
  max_tokens: "限制模型本次回复最多输出的 token 数。",
  thinking_enable: "开启或关闭思考模式；关闭后模型直接生成结果，延迟更低。",
  thinking_budget: "思考模式下最多用于推理的 token 预算。",
  temperature: "控制回复随机性，数值越高越发散，越低越稳定。",
  top_p: "核采样阈值，只从累计概率达到该值的候选 token 中采样。",
  top_k: "只从概率最高的 K 个 token 中选择，值越小输出越集中。",
  parallel_tool_calls: "允许模型在一次回复中并行发起多个工具调用。",
  voice: "设置语音输出音色，仅语音或多模态模型生效。",
  reasoning_effort: "控制推理强度，值越高思考越充分但耗时和成本更高。",
  frequency_penalty: "降低重复内容出现的概率，值越高重复越少。",
  presence_penalty: "鼓励引入新话题，值越高越倾向避免重复已有内容。",
  seed: "随机种子，设置后尽量让相同输入的生成结果更可复现。",
  stop: "遇到指定字符串时提前停止生成。",
  dimensions: "输出向量的维度，必须与索引用维度一致。",
}

function helpText(field: SchemaField): string {
  return FIELD_HELP[field.key] || field.description || `模型参数：${field.label}`
}

function numberValue(field: SchemaField): number | undefined {
  const value = props.parameters?.[field.key]
  if (typeof value === "number") return value
  return typeof field.defaultValue === "number" ? field.defaultValue : undefined
}

function textValue(field: SchemaField): string {
  const value = props.parameters?.[field.key]
  if (value !== null && value !== undefined) return String(value)
  return typeof field.defaultValue === "string" ? field.defaultValue : ""
}

function boolValue(field: SchemaField): boolean {
  const value = props.parameters?.[field.key]
  if (typeof value === "boolean") return value
  return field.defaultValue === true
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

function resetParam(field: SchemaField): void {
  const value = field.defaultValue
  setParam(field.key, value === undefined || value === null ? null : value)
}
</script>

<template>
  <div class="ops-sec">参数</div>
  <div v-if="fields.length" class="ops-params">
    <div v-if="valueFields.length" class="ops-field-grid ops-field-grid--params">
      <label v-for="field in valueFields" :key="field.key" class="sketch-field">
        <span class="sketch-field__label">
          <span class="param-field__label">
            {{ field.label }}
            <ParamFieldActions
              :help="helpText(field)"
              :field-label="field.label"
              @reset="resetParam(field)"
            />
          </span>
        </span>
        <el-select
          v-if="field.options.length"
          :model-value="parameters?.[field.key]"
          @update:model-value="setParam(field.key, $event)"
        >
          <el-option
            v-for="option in field.options"
            :key="String(option)"
            :label="String(option)"
            :value="option"
          />
        </el-select>
        <el-input-number
          v-else-if="field.type === 'number' || field.type === 'integer'"
          :model-value="numberValue(field)"
          :min="field.minimum"
          :max="field.maximum"
          :step="field.step"
          :precision="field.precision"
          controls-position="right"
          @update:model-value="setParam(field.key, $event)"
        />
        <el-input
          v-else
          :model-value="textValue(field)"
          @update:model-value="setParam(field.key, $event)"
        />
      </label>
    </div>
    <div v-if="switchFields.length" class="ops-field-grid ops-field-grid--switches">
      <div v-for="field in switchFields" :key="field.key" class="param-switch-field">
        <span class="param-field__label">
          {{ field.label }}
          <ParamFieldActions
            :help="helpText(field)"
            :field-label="field.label"
            @reset="resetParam(field)"
          />
        </span>
        <el-switch
          :model-value="boolValue(field)"
          @update:model-value="setParam(field.key, $event)"
        />
      </div>
    </div>
  </div>
  <p v-else class="model-params__empty">当前模型没有额外参数</p>
</template>

<style scoped>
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
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--app-space-sm);
  align-items: end;
}

.ops-field-grid--params {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.ops-field-grid--switches {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.ops-field-grid :deep(.el-input-number) {
  width: 100%;
}

.model-params__empty {
  margin: 0;
  font-size: var(--app-size-xs);
  color: var(--app-text-secondary);
}

.param-field__label {
  display: inline-flex;
  align-items: center;
  gap: var(--app-space-2);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-secondary);
}

.param-switch-field {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
}
</style>
