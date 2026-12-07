<template>
  <el-drawer
    :model-value="modelValue"
    :title="title"
    :size="drawerSize"
    :append-to-body="true"
    :close-on-click-modal="mode === 'read'"
    :before-close="beforeClose"
    class="app-detail-drawer"
    :data-overlay-id="overlay.id"
    data-overlay-template="DetailDrawer"
    @update:model-value="onVisibleChange"
  >
    <template #header>
      <div class="app-overlay-head">
        <span class="app-overlay-dot app-overlay-dot--case" aria-hidden="true" />
        <span class="app-overlay-title el-drawer__title">{{ title }}</span>
      </div>
    </template>
    <div class="app-detail-drawer__body">
      <slot />
    </div>
    <template v-if="$slots.footer" #footer>
      <div class="app-detail-drawer__actions">
        <slot name="footer" />
      </div>
    </template>
  </el-drawer>
</template>

<script setup lang="ts">
import { computed } from "vue"
import type { OverlayCloseReason } from "./overlay-close"
import { useOverlayGuard } from "@/shared/composables/useOverlayGuard"

const props = withDefaults(
  defineProps<{
    modelValue: boolean
    title: string
    size?: "md" | "lg"
    mode?: "read" | "edit"
    beforeClose?: (done: () => void) => void
  }>(),
  { size: "md", mode: "read", beforeClose: undefined },
)

const emit = defineEmits<{
  "update:modelValue": [value: boolean]
  "close": []
  "close-request": [reason: OverlayCloseReason]
}>()

const overlay = useOverlayGuard("DetailDrawer", () => props.modelValue, requestClose)

const drawerSize = computed(() =>
  props.size === "lg" ? "var(--comp-drawer-width-lg)" : "var(--comp-drawer-width-md)",
)

function requestClose(reason: OverlayCloseReason): void {
  overlay.reportClose(reason)
  emit("close-request", reason)
  if (reason !== "programmatic") emit("update:modelValue", false)
  if (reason === "action" || reason === "dismiss") emit("close")
}

function onVisibleChange(value: boolean): void {
  if (!value) requestClose("dismiss")
  else emit("update:modelValue", true)
}

defineExpose({ requestClose })
</script>

<style scoped>
.app-detail-drawer__body {
  display: grid;
  gap: var(--app-space-md);
}

.app-detail-drawer__actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--app-space-sm);
}
</style>
