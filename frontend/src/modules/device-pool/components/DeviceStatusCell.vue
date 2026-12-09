<script setup lang="ts">
import { statusTag } from "../helpers"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import ControlChip, { type ChipTone } from "@/shared/components/controls/ControlChip.vue"
import { truncateText } from "@/shared/helpers/text"
import { isExecutionOccupied } from "@/shared/helpers/deviceOccupancy"
import type { DeviceRecord } from "@/shared/types/device"

defineProps<{
  device: DeviceRecord
}>()

function chipTone(status: string): ChipTone {
  const type = statusTag(status).type
  if (type === "success") return "success"
  if (type === "warning") return "warning"
  if (type === "danger") return "danger"
  return "neutral"
}
</script>

<template>
  <div class="status-cell">
    <ControlChip
      variant="status"
      :label="statusTag(device.status).text"
      :tone="chipTone(device.status)"
      dot
    />
    <AppTooltip v-if="isExecutionOccupied(device)" :content="device.occupied_by">
      <ControlChip variant="status" tone="running" label="执行中" dot />
    </AppTooltip>
    <AppTooltip v-else-if="device.occupied_by" :content="device.occupied_by">
      <ControlChip
        variant="status"
        tone="warning"
        :label="`占用中 · ${truncateText(device.occupied_by, 12)}`"
      />
    </AppTooltip>
    <AppTooltip v-else-if="device.locked_by" :content="device.locked_by">
      <ControlChip
        variant="status"
        tone="neutral"
        :label="`已绑定 · ${truncateText(device.locked_by, 12)}`"
      />
    </AppTooltip>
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
</style>
