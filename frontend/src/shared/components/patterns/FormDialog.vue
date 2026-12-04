<template>
  <el-dialog
    :model-value="modelValue"
    :title="title"
    :width="dialogWidth"
    :append-to-body="true"
    :destroy-on-close="true"
    :close-on-click-modal="false"
    class="app-form-dialog"
    @update:model-value="onVisibleChange"
  >
    <div class="app-form-dialog__body">
      <slot />
    </div>
    <template #footer>
      <slot name="footer">
        <div class="app-form-dialog__actions">
          <DoodleBtn tone="paper" type="button" @click="emit('cancel')">取消</DoodleBtn>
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
}>()

const dialogWidth = computed(() =>
  props.size === "wide" ? "var(--comp-dialog-width-lg)" : "var(--comp-dialog-width-md)",
)

function onVisibleChange(value: boolean): void {
  emit("update:modelValue", value)
}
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
