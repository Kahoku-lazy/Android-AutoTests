<template>
  <el-dialog
    :model-value="modelValue"
    :title="title"
    :width="dialogWidth"
    :append-to-body="true"
    :destroy-on-close="true"
    :close-on-click-modal="false"
    class="app-form-dialog"
    :data-overlay-id="overlay.id"
    data-overlay-template="FormDialog"
    @update:model-value="onVisibleChange"
  >
    <template #header>
      <div class="app-overlay-head">
        <span class="app-overlay-dot" aria-hidden="true" />
        <span class="app-overlay-title el-dialog__title">{{ title }}</span>
      </div>
    </template>
    <div class="app-form-dialog__body">
      <slot />
    </div>
    <template #footer>
      <slot name="footer">
        <div class="app-form-dialog__actions">
          <DoodleBtn tone="paper" type="button" @click="requestClose('action')">取消</DoodleBtn>
          <DoodleBtn
            tone="yellow"
            type="button"
            :disabled="submitting || submitDisabled"
            @click="emit('submit')"
          >
            {{ submitting ? "提交中…" : submitText }}
          </DoodleBtn>
        </div>
      </slot>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { computed } from "vue"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import type { OverlayCloseReason } from "./overlay-close"
import { useOverlayGuard } from "@/shared/composables/useOverlayGuard"

const props = withDefaults(
  defineProps<{
    modelValue: boolean
    title: string
    submitText: string
    size?: "narrow" | "wide"
    submitting?: boolean
    submitDisabled?: boolean
  }>(),
  { size: "narrow", submitting: false, submitDisabled: false },
)

const emit = defineEmits<{
  "update:modelValue": [value: boolean]
  "submit": []
  "cancel": []
  "close-request": [reason: OverlayCloseReason]
}>()

const overlay = useOverlayGuard("FormDialog", () => props.modelValue, requestClose)

const dialogWidth = computed(() =>
  props.size === "wide" ? "var(--comp-dialog-width-lg)" : "var(--comp-dialog-width-md)",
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
.app-form-dialog__body {
  display: grid;
  gap: var(--app-space-md);
}

.app-form-dialog__actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--app-space-sm);
}
</style>
