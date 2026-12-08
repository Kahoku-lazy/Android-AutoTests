<template>
  <NoticeDialog
    :model-value="visible"
    title="提示"
    dismiss-text="知道了"
    @update:model-value="onVisibleChange"
  >
    <p class="error-message" data-testid="login-error-message">{{ message }}</p>
  </NoticeDialog>
</template>

<script setup lang="ts">
import NoticeDialog from "@/shared/components/patterns/NoticeDialog.vue"

defineProps<{
  message: string
  visible: boolean
}>()

const emit = defineEmits<{
  close: []
}>()

function onVisibleChange(value: boolean): void {
  if (!value) emit("close")
}
</script>

<style scoped>
.error-message {
  margin: 0;
  font-size: var(--app-size-sm);
  line-height: var(--app-line-height-relaxed);
  color: var(--app-text-primary);
  word-break: break-word;
  max-height: min(40vh, var(--px-240));
  overflow-y: auto;
}
</style>
