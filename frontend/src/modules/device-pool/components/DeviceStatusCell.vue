<script setup lang="ts">
import { statusTag } from "../helpers"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import { isExecutionOccupied } from "@/shared/helpers/deviceOccupancy"
import type { DeviceRecord } from "@/shared/types/device"

defineProps<{
  device: DeviceRecord
}>()
</script>

<template>
  <div class="status-cell">
    <el-tag :type="statusTag(device.status).type" size="small" effect="dark" round>{{
      statusTag(device.status).text
    }}</el-tag>
    <AppTooltip v-if="isExecutionOccupied(device)" :content="device.occupied_by">
      <span class="badge badge-exec">执行中</span>
    </AppTooltip>
    <AppTooltip v-else-if="device.occupied_by" :content="device.occupied_by">
      <span class="badge badge-process">占用中: {{ device.occupied_by }}</span>
    </AppTooltip>
    <span v-else-if="device.locked_by" class="badge badge-locked">
      已绑定: {{ device.locked_by }}
    </span>
  </div>
</template>

<style scoped>
.status-cell {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--app-space-6);
  justify-content: center;
}
.status-cell :deep(.el-tag) {
  border-radius: var(--app-radius-pill) !important;
  font-weight: var(--app-font-weight-bold) !important;
  font-size: var(--app-size-xs) !important;
  border: var(--size-stroke-hairline) solid transparent !important;
  padding: 0 var(--app-space-10) !important;
}
.status-cell :deep(.el-tag--success) {
  background: var(--app-status-success-bg) !important;
  color: var(--app-status-success-text) !important;
  border-color: var(--app-status-success) !important;
}
.status-cell :deep(.el-tag--warning) {
  background: var(--app-status-danger-bg) !important;
  color: var(--app-status-danger-text) !important;
  border-color: var(--app-status-danger) !important;
}
.status-cell :deep(.el-tag--info) {
  background: var(--app-bg-subtle) !important;
  color: var(--app-text-secondary) !important;
  border-color: var(--app-border-light) !important;
}
.status-cell :deep(.el-tag--danger) {
  background: var(--app-status-danger-bg) !important;
  color: var(--app-status-danger-text) !important;
  border-color: var(--app-status-danger) !important;
}
.badge {
  font-size: var(--app-size-xs);
  padding: var(--px-1) var(--app-space-sm);
  border-radius: var(--app-radius-pill);
  font-weight: var(--app-font-weight-bold);
  max-width: var(--px-130);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.badge-exec {
  background: var(--app-status-danger-bg);
  color: var(--app-status-danger-text);
  border: var(--size-stroke-hairline) solid var(--app-status-danger);
}
.badge-process {
  background: var(--app-status-warning-bg);
  color: var(--app-warning-text);
  border: var(--size-stroke-hairline) solid var(--c-dashboard);
}
.badge-locked {
  background: var(--app-status-purple-bg);
  color: var(--app-status-purple-text);
  border: var(--size-stroke-hairline) solid var(--app-status-purple-border);
}
</style>
