<script setup lang="ts">
import { computed } from "vue"
import type { DeviceRecord } from "@/shared/types/device"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import { IconDevice } from "@/shared/icons/index"
import { displayModel, deviceAddress } from "../helpers"

const props = defineProps<{
  device: DeviceRecord

  selected?: boolean
}>()

const tone = computed(() => {
  if (props.device.status === "ONLINE") return "online"
  if (props.device.status === "BUSY") return "busy"
  return "off"
})

const address = computed(() => deviceAddress(props.device))
</script>

<template>
  <div class="dev-id" :class="{ 'is-selected': selected }">
    <span class="dev-id__badge" :class="`dev-id__badge--${tone}`" aria-hidden="true">
      <IconDevice :size="16" />
      <span class="dev-id__dot"></span>
    </span>
    <div class="dev-id__text">
      <p class="dev-id__model">{{ displayModel(device) }}</p>
      <div class="dev-id__meta">
        <AppTooltip :content="device.serial">
          <code>{{ device.serial }}</code>
        </AppTooltip>
        <AppTooltip :content="address">
          <span>{{ address }}</span>
        </AppTooltip>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dev-id {
  display: flex;
  align-items: center;
  gap: var(--app-space-10);
  min-width: 0;
  padding-left: var(--app-space-2);
  text-align: left;
}

.dev-id__badge {
  position: relative;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  width: var(--px-32);
  height: var(--px-32);
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: 50%;
  color: var(--app-nav-text);
  background: color-mix(in srgb, var(--c-device) 24%, var(--app-bg-card));
}

.dev-id.is-selected .dev-id__badge {
  box-shadow: 0 0 0 2px var(--c-device);
}

.dev-id__badge--busy {
  background: color-mix(in srgb, var(--c-dashboard) 28%, var(--app-bg-card));
}

.dev-id__badge--off {
  background: var(--app-bg-subtle);
  color: var(--app-text-secondary);
  opacity: 0.8;
}

.dev-id__dot {
  position: absolute;
  right: -2px;
  bottom: -2px;
  width: var(--px-9);
  height: var(--px-9);
  border-radius: 50%;
  border: var(--size-stroke-base) solid var(--app-bg-card);
  background: var(--app-status-success);
}

.dev-id__badge--busy .dev-id__dot {
  background: var(--c-dashboard);
}

.dev-id__badge--off .dev-id__dot {
  background: var(--app-text-muted);
}

.dev-id__text {
  min-width: 0;
}

.dev-id__model {
  margin: 0 0 var(--app-space-xs);
  font-weight: var(--app-font-weight-heavy);
  font-size: var(--app-size-sm);
  line-height: var(--app-line-height-tight);
  color: var(--app-text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.dev-id__meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--app-space-xs) var(--app-space-10);
  font-size: var(--app-size-sm);
  font-weight: var(--app-font-weight-semibold);
  color: var(--app-text-secondary);
}

.dev-id__meta code {
  font-family: var(--app-font-mono);
  font-size: var(--app-size-sm);
  font-weight: var(--app-font-weight-bold);
  color: var(--app-nav-text);
  background: var(--app-bg-subtle);
  border: var(--size-stroke-hairline) solid var(--app-border-light);
  border-radius: var(--app-radius-sm);
  padding: var(--px-1) var(--app-space-6);
}
</style>
