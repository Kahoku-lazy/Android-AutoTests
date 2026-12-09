<script setup lang="ts">
import { computed } from "vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import { formatBytes } from "@/shared/helpers/bytes"

const props = withDefaults(
  defineProps<{
    name: string
    size?: number
    thumb?: string
    kind?: string
    busy?: boolean
  }>(),
  { size: 0, thumb: "", kind: "", busy: false },
)

defineEmits<{ remove: [] }>()

const sizeText = computed(() => (props.size ? formatBytes(props.size) : ""))
</script>

<template>
  <span class="attachment-chip" :class="{ 'is-busy': busy }" :aria-busy="busy">
    <img v-if="thumb && kind === 'image'" class="attachment-chip__thumb" :src="thumb" alt="" />
    <AppTooltip :content="name">
      <span class="attachment-chip__name">{{ name }}</span>
    </AppTooltip>
    <span v-if="sizeText" class="attachment-chip__size">{{ sizeText }}</span>
    <button
      v-if="!busy"
      type="button"
      class="attachment-chip__remove"
      :aria-label="`移除附件 ${name}`"
      @click="$emit('remove')"
    >
      ✕
    </button>
  </span>
</template>

<style scoped>
.attachment-chip {
  display: inline-flex;
  align-items: center;
  gap: var(--app-space-xs);
  max-width: 100%;
  padding: var(--app-space-2) var(--app-space-sm);
  border: var(--size-stroke-hairline) solid var(--app-border-strong);
  border-radius: var(--app-radius-sm);
  background: var(--app-bg-card);
  color: var(--ink);
  font-size: var(--app-size-xs);
}

.attachment-chip.is-busy {
  color: var(--app-text-secondary);
}

.attachment-chip__thumb {
  width: var(--px-24);
  height: var(--px-24);
  border: var(--size-stroke-hairline) solid var(--app-border-strong);
  border-radius: var(--app-radius-sm);
  object-fit: cover;
}

.attachment-chip__name {
  overflow: hidden;
  max-width: var(--px-200);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.attachment-chip__size {
  color: var(--app-text-secondary);
}

.attachment-chip__remove {
  border: 0;
  background: transparent;
  color: var(--app-text-secondary);
  font-family: inherit;
  font-size: var(--app-size-xs);
  line-height: var(--app-line-height-flat);
  cursor: pointer;
}

.attachment-chip__remove:hover {
  color: var(--app-status-danger-text);
}

.attachment-chip__remove:focus-visible {
  outline: var(--size-stroke-base) solid var(--c-dashboard);
  outline-offset: var(--px-2);
}
</style>
