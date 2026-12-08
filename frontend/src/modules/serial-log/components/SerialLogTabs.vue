<script setup lang="ts">
defineProps<{
  items: { key: string; label: string }[]
  modelValue: string
}>()

const emit = defineEmits<{ "update:modelValue": [key: string] }>()
</script>

<template>
  <div class="sl-tabs" role="tablist">
    <button
      v-for="item in items"
      :key="item.key"
      type="button"
      role="tab"
      class="sl-tab"
      :class="{ 'is-active': item.key === modelValue }"
      :aria-selected="item.key === modelValue"
      @click="emit('update:modelValue', item.key)"
    >
      {{ item.label }}
    </button>
  </div>
</template>

<style scoped>
.sl-tabs {
  display: inline-flex;
  gap: var(--app-space-sm);
}

.sl-tab {
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: 2px;
  background: var(--app-bg-card);
  color: var(--app-text-primary);
  padding: var(--app-space-6) var(--app-space-md);
  font-family: inherit;
  font-size: var(--app-size-sm);
  font-weight: var(--app-font-weight-heavy);
  box-shadow: 2px 2px 0 0 var(--ink);
  transition:
    transform var(--app-duration-fast) var(--app-ease),
    box-shadow var(--app-duration-fast) var(--app-ease);
}

.sl-tab:hover {
  transform: translate(-1px, -1px);
  box-shadow: 3px 3px 0 0 var(--ink);
}

.sl-tab.is-active {
  background: var(--c-dashboard);
}

.sl-tab:focus-visible {
  outline: var(--size-stroke-base) solid var(--c-dashboard);
  outline-offset: var(--px-2);
}

@media (prefers-reduced-motion: reduce) {
  .sl-tab,
  .sl-tab:hover {
    transform: none;
    transition: none;
  }
}
</style>
