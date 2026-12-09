<script setup lang="ts">
export type StatusDotTone = "running" | "success" | "danger" | "neutral"

withDefaults(
  defineProps<{
    tone?: StatusDotTone
    label?: string
  }>(),
  { tone: "neutral", label: "" },
)
</script>

<template>
  <span
    class="status-dot"
    :class="`status-dot--${tone}`"
    :role="label ? 'img' : undefined"
    :aria-label="label || undefined"
    :aria-hidden="label ? undefined : 'true'"
  />
</template>

<style scoped>
.status-dot {
  display: inline-block;
  flex: none;
  width: var(--px-10);
  height: var(--px-10);
  border-radius: 50%;
  background: var(--app-text-secondary);
}

.status-dot--running {
  background: var(--color-blue-53-s53-fill-ui);
}

.status-dot--success {
  background: var(--color-green-33-s46-fill-ui);
}

.status-dot--danger {
  background: var(--color-red-46-s52-fill-ui);
}

.status-dot--neutral {
  background: var(--app-text-secondary);
}
</style>
