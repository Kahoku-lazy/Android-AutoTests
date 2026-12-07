<template>
  <el-drawer
    :model-value="modelValue"
    :title="title"
    :size="drawerSize"
    :append-to-body="true"
    :close-on-click-modal="mode === 'read'"
    :before-close="beforeClose"
    class="app-detail-drawer"
    @update:model-value="onVisibleChange"
  >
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
}>()

const drawerSize = computed(() =>
  props.size === "lg" ? "var(--comp-drawer-width-lg)" : "var(--comp-drawer-width-md)",
)

function onVisibleChange(value: boolean): void {
  emit("update:modelValue", value)
  if (!value) emit("close")
}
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
