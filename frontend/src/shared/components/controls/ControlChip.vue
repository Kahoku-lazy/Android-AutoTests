<script setup lang="ts">
export type ChipTone = "neutral" | "success" | "warning" | "danger" | "info"

withDefaults(
  defineProps<{
    label: string
    tone?: ChipTone
    dot?: boolean
  }>(),
  { tone: "neutral", dot: false },
)
</script>

<template>
  <span class="control-chip" :class="`control-chip--${tone}`">
    <span v-if="dot" class="control-chip__dot" aria-hidden="true" />
    <slot>{{ label }}</slot>
  </span>
</template>
