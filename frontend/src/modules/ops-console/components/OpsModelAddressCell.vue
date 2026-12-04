<script setup lang="ts">
import { computed } from "vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import type { OpsModelConfig } from "../types"

const props = defineProps<{ config: OpsModelConfig }>()

const parts = computed(() => {
  const raw = (props.config.base_url || "").trim()
  if (!raw) return null
  try {
    const parsed = new URL(raw)
    const path = `${parsed.pathname}${parsed.search}`
    return { host: parsed.host, path: path === "/" ? "" : path, full: raw }
  } catch {
    return { host: raw, path: "", full: raw }
  }
})

const emptyLabel = computed(() => {
  const kind = props.config.model_kind || "chat"
  return kind === "tts" || kind === "embedding" ? "不需要" : "厂商默认"
})
</script>

<template>
  <AppTooltip v-if="parts" :content="parts.full">
    <div class="ops-addr">
      <span class="ops-addr__host">{{ parts.host }}</span>
      <span v-if="parts.path" class="ops-addr__path">{{ parts.path }}</span>
    </div>
  </AppTooltip>
  <span v-else class="ops-addr--empty">{{ emptyLabel }}</span>
</template>

<style scoped>
.ops-addr {
  display: flex;
  flex-direction: column;
  gap: var(--ops-line-gap);
  min-width: 0;
  line-height: var(--app-line-height-tight);
}

.ops-addr__host,
.ops-addr__path {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-family: var(--app-font-mono);
  font-size: var(--app-size-xs);
}

.ops-addr__host {
  color: var(--app-text-primary);
}

.ops-addr__path {
  color: var(--app-text-secondary);
}

.ops-addr--empty {
  font-size: var(--app-size-xs);
  color: var(--app-text-secondary);
}
</style>
