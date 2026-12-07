<script setup lang="ts">
defineOptions({ inheritAttrs: false })

withDefaults(
  defineProps<{
    modelValue: string
    placeholder?: string
    clearable?: boolean
    width?: "sm" | "md" | "full"
  }>(),
  { placeholder: "搜索", clearable: true, width: "md" },
)

const emit = defineEmits<{
  "update:modelValue": [value: string]
  "enter": [value: string]
}>()
</script>

<template>
  <div class="control-search" :class="`control-search--${width}`">
    <el-input
      v-bind="$attrs"
      :model-value="modelValue"
      :placeholder="placeholder"
      :clearable="clearable"
      @update:model-value="emit('update:modelValue', $event)"
      @keyup.enter="emit('enter', modelValue)"
    >
      <template v-if="$slots.prefix" #prefix>
        <slot name="prefix" />
      </template>
    </el-input>
  </div>
</template>
