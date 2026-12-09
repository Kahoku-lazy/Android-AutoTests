<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    tone?: "paper" | "danger"
    disabled?: boolean
    loading?: boolean
    type?: "button" | "submit" | "reset"
  }>(),
  {
    tone: "paper",
    disabled: false,
    loading: false,
    type: "button",
  },
)

const emit = defineEmits<{
  click: [e: MouseEvent]
}>()

function onClick(e: MouseEvent) {
  if (props.disabled || props.loading || e.defaultPrevented) return
  emit("click", e)
}
</script>

<template>
  <button
    class="control-key"
    :class="[tone === 'danger' ? 'control-key--danger' : '', { 'is-loading': loading }]"
    :type="type"
    :disabled="disabled || loading"
    :aria-busy="loading"
    @click="onClick"
  >
    <slot />
  </button>
</template>
