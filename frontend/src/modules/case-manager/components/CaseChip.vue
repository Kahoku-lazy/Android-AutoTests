<script setup lang="ts">
import AppTooltip from "@/shared/components/AppTooltip.vue"

withDefaults(
  defineProps<{
    tone: string
    text: string

    hint?: string
  }>(),
  { hint: "" },
)
</script>

<template>
  <AppTooltip :content="hint || ''" :disabled="!hint">
    <span class="case-chip" :class="`case-chip--${tone}`">{{ text }}</span>
  </AppTooltip>
</template>

<style scoped>
.case-chip {
  display: inline-flex;
  align-items: center;
  padding: var(--px-1) var(--app-space-xs);
  border: var(--size-stroke-thin) solid var(--ink);
  border-radius: var(--app-radius-sm);
  color: var(--ink);
  font-size: var(--app-size-md);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-snug);
  white-space: nowrap;
}

.case-chip--p0 {
  background: var(--c-runner);
}

.case-chip--p1 {
  background: var(--c-dashboard);
}

.case-chip--p2 {
  background: color-mix(in srgb, var(--c-case) 32%, var(--color-lime-94-s48-fill-ui));
}

.case-chip--system {
  background: color-mix(in srgb, var(--c-workflow) 30%, var(--color-lime-94-s48-fill-ui));
}

.case-chip--business {
  background: color-mix(in srgb, var(--c-element) 24%, var(--color-lime-94-s48-fill-ui));
}

.case-chip--steps {
  background: var(--app-bg-card);
}

.case-chip--dirty {
  background: var(--c-dashboard);
}
</style>
