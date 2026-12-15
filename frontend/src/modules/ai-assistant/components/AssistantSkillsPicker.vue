<script setup lang="ts">
import { computed } from "vue"
import type { SkillCatalogItem } from "../types"

const props = defineProps<{ modelValue: string[]; catalog: SkillCatalogItem[] }>()
const emit = defineEmits<{ "update:modelValue": [value: string[]] }>()

const GROUP_LABELS: { key: SkillCatalogItem["category"]; label: string }[] = [
  { key: "platform", label: "平台技能" },
  { key: "admin", label: "管理员专属" },
  { key: "general", label: "通用技能" },
]

const groups = computed(() =>
  GROUP_LABELS.map((group) => ({
    ...group,
    items: props.catalog.filter((item) => item.category === group.key),
  })),
)

const populatedGroups = computed(() => groups.value.filter((group) => group.items.length > 0))
const emptyGroupLabels = computed(() =>
  groups.value.filter((group) => !group.items.length).map((group) => group.label),
)

function onToggle(name: string, event: Event): void {
  const checked = (event.target as HTMLInputElement).checked
  const next = checked
    ? [...props.modelValue, name]
    : props.modelValue.filter((item) => item !== name)
  emit("update:modelValue", [...new Set(next)])
}
</script>

<template>
  <div class="assistant-field">
    <span class="assistant-field__label">技能</span>
    <p class="assistant-skills__hint">勾选技能会连同它声明的工具一起挂给助手。</p>
    <div v-for="group in populatedGroups" :key="group.key" class="assistant-skills__group">
      <p class="assistant-skills__title">{{ group.label }}（{{ group.items.length }}）</p>
      <label
        v-for="item in group.items"
        :key="item.name"
        class="assistant-skill"
        :class="{ 'is-checked': modelValue.includes(item.name) }"
      >
        <input
          type="checkbox"
          :checked="modelValue.includes(item.name)"
          @change="onToggle(item.name, $event)"
        />
        <span class="assistant-skill__body">
          <span class="assistant-skill__name">{{ item.name }}</span>
          <span class="assistant-skill__desc">{{ item.description }}</span>
          <span class="assistant-skill__tools">附带 {{ item.tools.length }} 个工具</span>
        </span>
      </label>
    </div>
    <p v-if="!catalog.length" class="assistant-skills__empty">暂无可用技能</p>
    <p v-else-if="emptyGroupLabels.length" class="assistant-skills__empty">
      {{ emptyGroupLabels.join("、") }}暂无可用
    </p>
  </div>
</template>

<style scoped>
.assistant-skills__hint {
  margin: 0;
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-snug);
}

.assistant-skills__group {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-sm);
}

.assistant-skills__title {
  margin: 0;
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-snug);
}

.assistant-skill {
  display: flex;
  align-items: flex-start;
  gap: var(--app-space-sm);
  padding: var(--app-space-sm) var(--app-space-md);
  border: var(--size-stroke-base) solid var(--comp-control-line);
  border-radius: var(--px-2);
  background: var(--app-bg-card);
  cursor: pointer;
}

.assistant-skill.is-checked {
  border-color: var(--comp-control-line-strong);
  background: var(--comp-control-bg-active);
}

.assistant-skill:focus-within {
  outline: var(--size-stroke-base) solid var(--comp-control-line-strong);
  outline-offset: var(--px-2);
}

.assistant-skill input {
  margin-top: var(--px-4);
}

.assistant-skill__body {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-xs);
  min-width: 0;
}

.assistant-skill__name {
  color: var(--app-text-primary);
  font-size: var(--app-size-md);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-snug);
}

.assistant-skill__desc,
.assistant-skill__tools {
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-snug);
}

.assistant-skills__empty {
  margin: 0;
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
  line-height: var(--app-line-height-snug);
}
</style>
