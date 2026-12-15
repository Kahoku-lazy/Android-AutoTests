<script setup lang="ts">
import { computed } from "vue"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"

const props = defineProps<{
  inputTypes: string[] | null
  probing: boolean
  editingId: number | null
}>()

const emit = defineEmits<{
  "update:inputTypes": [value: string[] | null]
  "probe": []
}>()

const capabilityOptions = [
  "text/plain",
  "image/png",
  "image/jpeg",
  "image/webp",
  "application/pdf",
  "application/x-thinking",
  "audio/wav",
  "audio/mpeg",
]

const capabilityValue = computed({
  get: () => props.inputTypes ?? [],
  set: (value: string[]) => {
    const cleaned = Array.from(new Set(value.map((item) => String(item).trim()).filter(Boolean)))
    emit("update:inputTypes", cleaned.length ? cleaned : null)
  },
})
</script>

<template>
  <div class="capability-grid">
    <label class="sketch-field">
      <span class="sketch-field__label">
        <span class="param-field__label">
          输入能力
          <DoodleBtn
            v-if="inputTypes !== null"
            tone="paper"
            @click="emit('update:inputTypes', null)"
          >
            自动
          </DoodleBtn>
        </span>
      </span>
      <el-select
        v-model="capabilityValue"
        multiple
        filterable
        allow-create
        default-first-option
        placeholder="自动（按模型卡片）"
      >
        <el-option
          v-for="option in Array.from(new Set([...capabilityOptions, ...(inputTypes || [])]))"
          :key="option"
          :label="option"
          :value="option"
        />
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

<style scoped>
.capability-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--app-space-md);
  align-items: end;
}

.param-field__label {
  display: inline-flex;
  align-items: center;
  gap: var(--app-space-2);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-secondary);
}
</style>
