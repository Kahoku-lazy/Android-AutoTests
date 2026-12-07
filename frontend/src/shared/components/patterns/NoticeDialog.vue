<template>
  <el-dialog
    :model-value="modelValue"
    :title="title"
    width="var(--comp-dialog-width-sm)"
    :append-to-body="true"
    class="app-notice-dialog"
    :data-overlay-id="overlay.id"
    data-overlay-template="NoticeDialog"
    @update:model-value="onVisibleChange"
  >
    <template #header>
      <div class="app-overlay-head">
        <span class="app-overlay-dot app-overlay-dot--info" aria-hidden="true" />
        <span class="app-overlay-title el-dialog__title">{{ title }}</span>
      </div>
    </template>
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
import type { OverlayCloseReason } from "./overlay-close"
import { useOverlayGuard } from "@/shared/composables/useOverlayGuard"

const props = withDefaults(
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
  "close-request": [reason: OverlayCloseReason]
}>()

const overlay = useOverlayGuard("NoticeDialog", () => props.modelValue, requestClose)

function requestClose(reason: OverlayCloseReason): void {
  overlay.reportClose(reason)
  emit("close-request", reason)
  if (reason === "action") emit("close")
  if (reason !== "programmatic") emit("update:modelValue", false)
}

function close(): void {
  requestClose("action")
}

function onVisibleChange(value: boolean): void {
  if (!value) requestClose("dismiss")
  else emit("update:modelValue", true)
}

defineExpose({ requestClose })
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
