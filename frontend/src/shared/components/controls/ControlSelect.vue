<script setup lang="ts">
type SelectValue = string | number | null

withDefaults(
  defineProps<{
    modelValue: SelectValue
    options: { label: string; value: string | number }[]
    placeholder?: string
    clearable?: boolean
    width?: "sm" | "md" | "full"
  }>(),
  { placeholder: "请选择", clearable: false, width: "md" },
)

const emit = defineEmits<{ "update:modelValue": [value: SelectValue] }>()
</script>

<template>
  <div class="control-select" :class="`control-select--${width}`">
    <el-select
      :model-value="modelValue"
      :placeholder="placeholder"
      :clearable="clearable"
      @update:model-value="emit('update:modelValue', $event)"
    >
      <el-option
        v-for="option in options"
        :key="option.value"
        :label="option.label"
        :value="option.value"
      />
    </el-select>
  </div>
</template>
