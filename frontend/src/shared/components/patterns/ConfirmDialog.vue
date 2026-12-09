<template>
  <el-dialog
    :model-value="modelValue"
    :title="title"
    width="var(--comp-dialog-width-sm)"
    :append-to-body="true"
    :destroy-on-close="true"
    :close-on-click-modal="false"
    class="app-confirm-dialog"
    :data-overlay-id="overlay.id"
    data-overlay-template="ConfirmDialog"
    @update:model-value="onVisibleChange"
  >
    <template #header>
      <div class="app-overlay-head">
        <span
          class="app-overlay-dot"
          :class="severity === 'danger' ? 'app-overlay-dot--danger' : 'app-overlay-dot--info'"
          aria-hidden="true"
        />
        <span class="app-overlay-title el-dialog__title">{{ title }}</span>
      </div>
    </template>
    <div class="app-confirm-dialog__body">
      <slot />
    </div>
    <template #footer>
      <div class="app-confirm-dialog__actions">
        <DoodleBtn tone="paper" type="button" @click="requestClose('action')">
          {{ cancelText }}
        </DoodleBtn>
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
import type { OverlayCloseReason } from "./overlay-close"
import { useOverlayGuard } from "@/shared/composables/useOverlayGuard"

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
  "close-request": [reason: OverlayCloseReason]
}>()

const overlay = useOverlayGuard("ConfirmDialog", () => props.modelValue, requestClose)

const confirmTone = computed<"paper" | "danger">(() =>
  props.severity === "danger" ? "danger" : "paper",
)

function requestClose(reason: OverlayCloseReason): void {
  overlay.reportClose(reason)
  emit("close-request", reason)
  if (reason === "action") emit("cancel")
  if (reason !== "programmatic") emit("update:modelValue", false)
}

function onVisibleChange(value: boolean): void {
  if (!value) requestClose("dismiss")
  else emit("update:modelValue", true)
}

defineExpose({ requestClose })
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
