<script setup lang="ts">
import AppTooltip from "@/shared/components/AppTooltip.vue"

defineProps<{
  help: string
  fieldLabel: string
}>()

const emit = defineEmits<{ reset: [] }>()
</script>

<template>
  <span class="param-field__actions">
    <AppTooltip :content="help" trigger="click">
      <button type="button" class="param-help" :aria-label="`${fieldLabel} 参数说明`">?</button>
    </AppTooltip>
    <AppTooltip content="还原默认值">
      <button
        type="button"
        class="param-reset"
        :aria-label="`${fieldLabel} 还原默认值`"
        @click="emit('reset')"
      >
        ↺
      </button>
    </AppTooltip>
  </span>
</template>

<style scoped>
.param-field__actions {
  display: inline-flex;
  align-items: center;
  gap: var(--app-space-2);
}

.param-help,
.param-reset {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: var(--px-18);
  height: var(--px-18);
  padding: 0;
  border: var(--px-1) solid var(--app-border-subtle);
  border-radius: var(--px-2);
  background: var(--app-bg-card);
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
  line-height: var(--app-line-height-flat);
  cursor: pointer;
}

.param-help {
  border-color: var(--el-color-primary);
  background: var(--el-color-primary);
  color: var(--app-bg-card);
}

.param-help:hover {
  border-color: var(--color-blue-42-s30-fill-ui);
  background: var(--color-blue-42-s30-fill-ui);
}

.param-reset:hover {
  color: var(--app-text-primary);
  border-color: var(--app-border-lighter);
}
</style>
