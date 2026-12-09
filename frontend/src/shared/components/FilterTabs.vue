<script setup>
import { computed, nextTick, ref } from "vue"

const props = defineProps({
  tabs: { type: Array, required: true },
  modelValue: { type: String, default: "all" },
  variant: { type: String, default: "default" },
  accent: { type: String, default: "" },
  semantics: {
    type: String,
    default: "filter",
    validator: (value) => ["filter", "tabs"].includes(value),
  },
})
const emit = defineEmits(["update:modelValue"])

const isTabs = computed(() => props.semantics === "tabs")
const tabButtons = ref([])
const activeIndex = computed(() => {
  const index = props.tabs.findIndex((tab) => tab.key === props.modelValue)
  return index === -1 ? 0 : index
})

const tabStyle = computed(() =>
  props.accent ? { "--tabs-accent": props.accent } : undefined,
)

function setTabRef(el, index) {
  if (el) tabButtons.value[index] = el
  else delete tabButtons.value[index]
}

function onKeydown(event, index) {
  if (!isTabs.value) return
  const keys = ["ArrowLeft", "ArrowRight", "Home", "End"]
  if (!keys.includes(event.key)) return
  event.preventDefault()
  const last = props.tabs.length - 1
  let next = index
  if (event.key === "Home") next = 0
  else if (event.key === "End") next = last
  else if (event.key === "ArrowLeft") next = index === 0 ? last : index - 1
  else next = index === last ? 0 : index + 1
  emit("update:modelValue", props.tabs[next].key)
  nextTick(() => tabButtons.value[next]?.focus())
}
</script>

<template>
  <div
    class="filter-tabs"
    :class="`filter-tabs--${variant}`"
    :style="tabStyle"
    :role="isTabs ? 'tablist' : undefined"
  >
    <button
      v-for="(tab, index) in tabs"
      :key="tab.key"
      :ref="(el) => setTabRef(el, index)"
      type="button"
      :role="isTabs ? 'tab' : undefined"
      class="filter-tab"
      :class="{ active: modelValue === tab.key }"
      :aria-selected="isTabs ? modelValue === tab.key : undefined"
      :aria-pressed="isTabs ? undefined : modelValue === tab.key"
      :aria-controls="isTabs && tab.panelId && tab.key === modelValue ? tab.panelId : undefined"
      :tabindex="isTabs ? (index === activeIndex ? 0 : -1) : undefined"
      :data-key="tab.key"
      @click="emit('update:modelValue', tab.key)"
      @keydown="onKeydown($event, index)"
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
  gap: var(--app-space-6);
  padding: var(--px-5) var(--app-space-14);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-bold);
  color: var(--app-text-secondary);
  background: var(--app-bg-card);
  border: var(--size-stroke-hairline) solid var(--app-border-light);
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
  font-family: var(--app-font-card-number);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-bold);
  line-height: var(--app-line-height-flat);
  color: var(--app-text-primary);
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
.filter-tabs--boxed {
  display: inline-flex;
  gap: var(--app-space-sm);
}

.filter-tabs--boxed .filter-tab {
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: var(--px-2);
  background: var(--app-bg-card);
  color: var(--app-text-primary);
  padding: var(--app-space-6) var(--app-space-md);
  font-family: inherit;
  font-size: var(--app-size-sm);
  font-weight: var(--app-font-weight-heavy);
  box-shadow: var(--px-2) var(--px-2) 0 0 var(--ink);
  transition:
    transform var(--app-duration-fast) var(--app-ease),
    box-shadow var(--app-duration-fast) var(--app-ease);
}

.filter-tabs--boxed .filter-tab:hover {
  border-color: var(--ink);
  transform: translate(-1px, -1px);
  box-shadow: var(--px-3) var(--px-3) 0 0 var(--ink);
}

.filter-tabs--boxed .filter-tab.active {
  background: var(--tabs-accent, var(--comp-control-tabs-active-bg));
}

.filter-tabs--boxed .filter-tab:focus-visible {
  outline: var(--size-stroke-base) solid var(--tabs-accent, var(--ink));
  outline-offset: var(--px-2);
}

@media (prefers-reduced-motion: reduce) {
  .filter-tabs--boxed .filter-tab,
  .filter-tabs--boxed .filter-tab:hover {
    transform: none;
    transition: none;
  }
}
</style>
