<script setup lang="ts">
export type ChipVariant = "type" | "status"
export type ChipTone = "info" | "warning" | "neutral" | "running" | "success" | "danger"

withDefaults(
  defineProps<{
    label: string
    variant?: ChipVariant
    tone?: ChipTone
    dot?: boolean
  }>(),
  { variant: "type", tone: "neutral", dot: false },
)
</script>

<template>
  <span class="control-chip" :class="[`control-chip--${variant}`, `control-chip--${tone}`]">
    <span v-if="dot && variant === 'status'" class="control-chip__dot" aria-hidden="true" />
    <slot>{{ label }}</slot>
  </span>
</template>
