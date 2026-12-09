<template>
  <DoodleBtn
    :tone="severity === 'danger' ? 'danger' : 'paper'"
    :disabled="disabled"
    @click.stop="handleClick"
  >
    <slot />
  </DoodleBtn>
</template>

<script setup lang="ts">
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import { confirmDecision, type ConfirmSeverity, type DecisionOptions } from "./confirm"

const props = withDefaults(
  defineProps<{
    message: string
    title?: string
    confirmText?: string
    severity?: ConfirmSeverity
    disabled?: boolean
  }>(),
  { title: "确认操作", confirmText: "确认", severity: "danger", disabled: false },
)

const emit = defineEmits<{
  confirm: []
  cancel: []
}>()

function buildOptions(): DecisionOptions {
  const base = { title: props.title, message: props.message, confirmText: props.confirmText }
  return props.severity === "danger"
    ? { ...base, severity: "danger" }
    : { ...base, severity: props.severity }
}

async function handleClick(): Promise<void> {
  if (props.disabled) return
  const confirmed = await confirmDecision(buildOptions())
  if (confirmed) emit("confirm")
  else emit("cancel")
}
</script>
