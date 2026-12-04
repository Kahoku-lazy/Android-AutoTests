<script setup>
defineProps({
  tabs: { type: Array, required: true },
  modelValue: { type: String, default: "all" },
  variant: { type: String, default: "default" },
})
const emit = defineEmits(["update:modelValue"])
</script>

<template>
  <div class="filter-tabs" :class="`filter-tabs--${variant}`">
    <button
      v-for="tab in tabs"
      :key="tab.key"
      type="button"
      class="filter-tab"
      :class="{ active: modelValue === tab.key }"
      :data-key="tab.key"
      @click="emit('update:modelValue', tab.key)"
    >
      {{ tab.label }}
      <span v-if="tab.count != null" class="filter-tab-count">{{ tab.count }}</span>
    </button>
  </div>
</template>

<style scoped>
.filter-tabs {
  display: flex;
  gap: var(--app-space-xs);
  flex-wrap: wrap;
}
.filter-tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 14px;
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-bold);
  color: var(--app-text-secondary);
  background: var(--app-bg-card);
  border: 1px solid var(--app-border-light);
  border-radius: var(--app-radius-pill);
  cursor: pointer;
  font-family: inherit;
  transition: all var(--app-duration);
}
.filter-tab:hover {
  color: var(--app-text-primary);
  border-color: var(--app-border-lighter);
}
.filter-tab.active {
  color: var(--app-text-primary);
  background: var(--app-bg-subtle);
  border-color: var(--ink);
}
.filter-tab-count {
  font-family: var(--app-font-mono);
  font-size: var(--app-size-xs);
  min-width: 18px;
  height: 18px;
  padding: 0 5px;
  border-radius: var(--app-radius-pill);
  background: var(--app-bg-subtle);
  border: 1px solid var(--app-border-light);
  display: inline-grid;
  place-items: center;
  color: var(--app-text-primary);
  line-height: 1;
}
.filter-tab.active .filter-tab-count {
  background: var(--app-bg-card);
  border-color: var(--ink);
}

.filter-tabs--solid .filter-tab {
  min-height: var(--comp-control-tabs-height);
  padding: 0 var(--comp-control-tabs-pad-x);
  border: var(--comp-control-stroke) solid var(--comp-control-line);
  border-radius: var(--comp-control-radius);
  background: var(--comp-control-bg);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-secondary);
  transition:
    border-color var(--app-duration-fast) var(--app-ease),
    background-color var(--app-duration-fast) var(--app-ease);
}
.filter-tabs--solid .filter-tab:hover {
  color: var(--app-text-primary);
  border-color: var(--comp-control-line-hover);
}
.filter-tabs--solid .filter-tab.active {
  color: var(--app-text-primary);
  border-color: var(--comp-control-line-strong);
  background: var(--comp-control-tabs-active-bg);
}
.filter-tabs--solid .filter-tab-count {
  min-width: var(--comp-control-tabs-height);
  height: var(--comp-control-tabs-height);
  border-color: var(--comp-control-line);
  background: var(--comp-control-tabs-active-bg);
}
</style>
