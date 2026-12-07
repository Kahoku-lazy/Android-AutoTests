<template>
  <el-dialog
    :model-value="modelValue"
    :title="title"
    width="var(--comp-dialog-width-sm)"
    :append-to-body="true"
    :destroy-on-close="true"
    :close-on-click-modal="false"
    class="app-confirm-dialog"
    @update:model-value="onVisibleChange"
  >
    <div class="app-confirm-dialog__body">
      <slot />
    </div>
    <template #footer>
      <div class="app-confirm-dialog__actions">
        <DoodleBtn tone="paper" type="button" @click="emit('cancel')">{{ cancelText }}</DoodleBtn>
        <DoodleBtn :tone="confirmTone" type="button" @click="emit('confirm')">
          {{ confirmText }}
        </DoodleBtn>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { computed } from "vue"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import type { ConfirmSeverity } from "./confirm"

const props = withDefaults(
  defineProps<{
    modelValue: boolean
    title: string
    confirmText: string
    severity: ConfirmSeverity
    cancelText?: string
  }>(),
  { cancelText: "取消" },
)

const emit = defineEmits<{
  "update:modelValue": [value: boolean]
  "confirm": []
  "cancel": []
}>()

const confirmTone = computed(() => (props.severity === "danger" ? "danger" : "yellow"))

function onVisibleChange(value: boolean): void {
  emit("update:modelValue", value)
  if (!value) emit("cancel")
}
</script>

<style scoped>
.app-confirm-dialog__body {
  color: var(--app-text-secondary);
  font-size: var(--app-size-sm);
  line-height: var(--app-line-height-relaxed);
}

.app-confirm-dialog__actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--app-space-sm);
}
</style>
