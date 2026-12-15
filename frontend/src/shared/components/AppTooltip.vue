<template>
  <el-tooltip
    :content="content"
    :placement="placement"
    :disabled="disabled"
    :offset="offset"
    :trigger="trigger"
    effect="light"
    popper-class="app-tooltip"
  >
    <slot />
  </el-tooltip>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    content: string
    placement?: "top" | "bottom" | "left" | "right"
    disabled?: boolean
    offset?: number
    trigger?: "hover" | "focus" | "click" | "contextmenu"
  }>(),
  { placement: "top", disabled: false, offset: 6, trigger: "hover" },
)
</script>
