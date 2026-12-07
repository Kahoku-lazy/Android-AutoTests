<script setup lang="ts">
type SegValue = string | number

const props = withDefaults(
  defineProps<{
    modelValue: SegValue
    items: { label: string; value: SegValue }[]
    ariaLabel?: string
  }>(),
  { ariaLabel: "分段选择" },
)

const emit = defineEmits<{ "update:modelValue": [value: SegValue] }>()

function select(value: SegValue): void {
  if (value === props.modelValue) return
  emit("update:modelValue", value)
}
</script>

<template>
  <nav class="control-seg" role="group" :aria-label="ariaLabel">
    <button
      v-for="item in items"
      :key="item.value"
      type="button"
      class="control-seg__item"
      :class="{ 'is-active': item.value === modelValue }"
      :aria-pressed="item.value === modelValue"
      @click="select(item.value)"
    >
      {{ item.label }}
    </button>
  </nav>
</template>
