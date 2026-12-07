<template>
  <DoodleBtn v-if="doodle" tone="danger" :disabled="disabled" @click.stop="handleClick">
    <slot />
  </DoodleBtn>
  <el-button v-else v-bind="$attrs" :disabled="disabled" @click.stop="handleClick">
    <slot />
  </el-button>
</template>

<script setup lang="ts">
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import { confirmDecision, type ConfirmSeverity, type DecisionOptions } from "./confirm"

defineOptions({ inheritAttrs: false })

const props = withDefaults(
  defineProps<{
    message: string
    title?: string
    confirmText?: string
    severity?: ConfirmSeverity
    doodle?: boolean
    disabled?: boolean
  }>(),
  { title: "确认操作", confirmText: "确认", severity: "danger", doodle: false, disabled: false },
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
