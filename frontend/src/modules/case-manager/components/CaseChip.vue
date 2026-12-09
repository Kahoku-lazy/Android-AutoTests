<script setup lang="ts">
import { computed } from "vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"

const props = withDefaults(
  defineProps<{
    tone: string
    text: string

    hint?: string
  }>(),
  { hint: "" },
)

const chipTone = computed<"info" | "warning" | "neutral">(() => {
  if (props.tone === "system") return "info"
  if (props.tone === "p2" || props.tone === "steps") return "neutral"
  return "warning"
})
</script>

<template>
  <AppTooltip :content="hint || ''" :disabled="!hint">
    <ControlChip variant="type" :tone="chipTone" :label="text" />
  </AppTooltip>
</template>
