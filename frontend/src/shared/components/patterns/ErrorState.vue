<script setup>
defineProps({
  message: { type: String, default: "加载失败" },
})

defineEmits(["retry"])
</script>

<template>
  <div class="error-state">
    <span class="error-state__text">{{ message }}</span>
    <button type="button" class="control-key" @click="$emit('retry')">
      <slot name="action">重试</slot>
    </button>
  </div>
</template>

<style scoped>
.error-state {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--app-space-md);
  padding: var(--app-space-sm) var(--app-space-lg);
  margin: 0 var(--app-space-lg);
  background: var(--app-error-bg);
  border: var(--size-stroke-base) solid var(--app-status-danger);
  border-radius: var(--app-radius-md);
  font-size: var(--app-size-sm);
  color: var(--app-status-danger-text);
  font-weight: var(--app-font-weight-semibold);
}
</style>
