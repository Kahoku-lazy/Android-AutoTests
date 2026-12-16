<script setup lang="ts">
import { computed } from "vue"

const STATUS_LABELS: Record<string, string> = {
  success: "成功",
  failed: "失败",
  running: "进行中",
  interrupted: "已中断",
  cancelled: "已取消",
  idle: "未执行",
}

const STATUS_ICONS: Record<string, string> = {
  success: "✓",
  failed: "✕",
  running: "⟳",
  interrupted: "⏸",
  cancelled: "⊘",
  idle: "○",
}

const props = defineProps<{ status?: string }>()

const known = computed(() =>
  props.status ? Object.prototype.hasOwnProperty.call(STATUS_LABELS, props.status) : false,
)

const label = computed(() => {
  if (!props.status) return ""
  return known.value ? STATUS_LABELS[props.status] : props.status
})

const icon = computed(() => (known.value && props.status ? STATUS_ICONS[props.status] : ""))
</script>

<template>
  <span v-if="label" class="activity-status" :class="`is-${status}`">
    <span v-if="icon" class="activity-status__icon" aria-hidden="true">{{ icon }}</span>
    <span>{{ label }}</span>
  </span>
</template>

<style scoped>
.activity-status {
  flex: none;
  display: inline-flex;
  align-items: center;
  gap: var(--app-space-xs);
  padding: 0 var(--app-space-xs);
  border: var(--size-stroke-base) solid color-mix(in srgb, var(--ink) 32%, transparent);
  border-radius: var(--comp-kpi-radius);
  background: var(--app-bg-subtle);
  color: var(--app-text-secondary);
  font-family: var(--app-font);
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-tight);
}

.activity-status__icon {
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-flat);
}

.activity-status.is-success {
  border-color: var(--app-status-success);
  background: var(--app-status-success-bg);
  color: var(--app-status-success-text);
}

.activity-status.is-success .activity-status__icon {
  color: var(--app-status-success-text);
}

.activity-status.is-failed {
  border-color: var(--app-status-danger);
  background: var(--app-status-danger-bg);
  color: var(--app-status-danger-text);
}

.activity-status.is-failed .activity-status__icon {
  color: var(--app-status-danger-text);
}
</style>
