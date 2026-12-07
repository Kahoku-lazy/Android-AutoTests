<template>
  <el-dialog
    :model-value="modelValue"
    :title="title"
    width="var(--comp-dialog-width-sm)"
    :append-to-body="true"
    class="app-notice-dialog"
    @update:model-value="onVisibleChange"
  >
    <div class="app-notice-dialog__body">
      <slot />
    </div>
    <template #footer>
      <slot name="footer">
        <div class="app-notice-dialog__actions">
          <DoodleBtn tone="yellow" type="button" @click="close">{{ dismissText }}</DoodleBtn>
        </div>
      </slot>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import DoodleBtn from "@/shared/components/DoodleBtn.vue"

withDefaults(
  defineProps<{
    modelValue: boolean
    title: string
    dismissText?: string
  }>(),
  { dismissText: "关闭" },
)

const emit = defineEmits<{
  "update:modelValue": [value: boolean]
  "close": []
}>()

function close(): void {
  emit("update:modelValue", false)
  emit("close")
}

function onVisibleChange(value: boolean): void {
  emit("update:modelValue", value)
  if (!value) emit("close")
}
</script>

<style scoped>
.app-notice-dialog__body {
  color: var(--app-text-secondary);
  font-size: var(--app-size-sm);
  line-height: var(--app-line-height-relaxed);
}

.app-notice-dialog__actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--app-space-sm);
}
</style>
