<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    tone?: "danger" | "teal" | "yellow" | "paper"
    disabled?: boolean
    type?: "button" | "submit" | "reset"
  }>(),
  {
    tone: "paper",
    disabled: false,
    type: "button",
  },
)

const emit = defineEmits<{
  click: [e: MouseEvent]
}>()

function onClick(e: MouseEvent) {
  if (props.disabled || e.defaultPrevented) return
  emit("click", e)
}
</script>

<template>
  <button
    class="doodle-btn"
    :class="[`doodle-btn--${tone}`, { 'is-disabled': disabled }]"
    :type="type"
    :disabled="disabled"
    @click="onClick"
  >
    <slot />
  </button>
</template>

<style scoped>
.doodle-btn {
  --dbtn-disabled-bg: var(--comp-dbtn-disabled-bg);
  --dbtn-disabled-ink: var(--comp-dbtn-disabled-ink);

  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--app-space-6);
  min-height: var(--px-32);
  padding: 0 var(--app-space-14);
  border: var(--size-stroke-sketch) solid var(--ink);
  border-radius: 2px;
  background: var(--app-bg-card);
  color: var(--app-text-primary);
  font-family: inherit;
  font-size: var(--app-size-sm);
  font-weight: var(--app-font-weight-heavy);
  line-height: var(--app-line-height-tight);
  box-shadow: 3px 3px 0 0 var(--ink);
  cursor: pointer;
  transition:
    transform var(--app-duration) var(--app-ease),
    box-shadow var(--app-duration) var(--app-ease);
}

.doodle-btn--danger {
  background: var(--comp-btn-danger-bg);
  color: var(--comp-btn-danger-ink);
}

.doodle-btn--teal {
  background: var(--c-case);
  color: var(--app-text-primary);
}

.doodle-btn--yellow {
  background: var(--c-dashboard);
  color: var(--app-text-primary);
}

.doodle-btn--paper {
  background: var(--app-bg-card);
  color: var(--app-text-primary);
}

.doodle-btn:hover:not(:disabled):not(.is-disabled) {
  transform: translate(-1px, -1px);
  box-shadow: 4px 4px 0 0 var(--ink);
}

.doodle-btn:active:not(:disabled):not(.is-disabled) {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0 0 var(--ink);
}

.doodle-btn:focus-visible {
  outline: var(--size-stroke-base) solid var(--c-dashboard);
  outline-offset: 2px;
}

.doodle-btn.is-disabled,
.doodle-btn:disabled {
  background: var(--dbtn-disabled-bg);
  color: var(--dbtn-disabled-ink);
  cursor: not-allowed;
  box-shadow: 3px 3px 0 0 var(--color-ink-73-s00-fill-ui);
}

.doodle-btn.is-disabled:hover,
.doodle-btn:disabled:hover {
  transform: none;
  box-shadow: 3px 3px 0 0 var(--color-ink-73-s00-fill-ui);
}

@media (prefers-reduced-motion: reduce) {
  .doodle-btn {
    transition: none;
  }
  .doodle-btn:hover:not(:disabled):not(.is-disabled),
  .doodle-btn:active:not(:disabled):not(.is-disabled) {
    transform: none;
  }
}
</style>
