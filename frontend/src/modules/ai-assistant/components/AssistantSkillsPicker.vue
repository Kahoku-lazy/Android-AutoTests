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
    <div v-for="group in groups" :key="group.key" class="assistant-skills__group">
      <p class="assistant-skills__title">{{ group.label }}</p>
      <label v-for="item in group.items" :key="item.name" class="assistant-skill">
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
      <p v-if="!group.items.length" class="assistant-skills__empty">暂无技能</p>
    </div>
  </div>
</template>

<style scoped>
.assistant-skills__hint {
  margin: 0;
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
}

.assistant-skills__group {
  margin-top: var(--app-space-sm);
}

.assistant-skills__title {
  margin: 0 0 var(--app-space-xs);
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
}

.assistant-skill {
  display: flex;
  align-items: flex-start;
  gap: var(--app-space-xs);
  padding: var(--app-space-xs) 0;
  font-size: var(--app-size-sm);
  cursor: pointer;
}

.assistant-skill__body {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-2);
}

.assistant-skill__name {
  font-family: var(--font-mono);
  font-size: var(--app-size-xs);
}

.assistant-skill__desc,
.assistant-skill__tools {
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
  line-height: var(--app-line-height-snug);
}

.assistant-skills__empty {
  margin: 0;
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
}
</style>
