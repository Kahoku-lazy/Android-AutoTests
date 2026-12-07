<script setup lang="ts">
import { computed } from "vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import type { ReportSpan, ReportStep, ReportTracePart } from "../types"

const props = defineProps<{
  part: ReportTracePart
  steps: ReportStep[]
}>()

const emit = defineEmits<{ open: [span: ReportSpan] }>()

const timeline = computed(() => {
  const spans = props.part.spans || []
  const total = spans.reduce((max, span) => Math.max(max, Number(span.end_ms) || 0), 0)
  if (!total) return null
  const bar = (span: ReportSpan) => {
    const start = Number(span.start_ms) || 0
    const end = Math.max(Number(span.end_ms) || 0, start)
    return {
      key: `${span.kind}-${span.name}-${span.round}-${start}`,
      left: `${Math.max(0, Math.min((start / total) * 100, 100))}%`,
      width: `${Math.max(((end - start) / total) * 100, 0.6)}%`,
      title: `${span.name} · 第 ${span.round} 轮 · ${Math.round((end - start) * 10) / 10} ms`,
      span,
    }
  }
  const ticks: { key: string; left: string; label: string }[] = []
  const stepMs = total <= 20000 ? 5000 : total <= 60000 ? 10000 : 15000
  for (let tick = 0; tick <= total; tick += stepMs) {
    ticks.push({
      key: `tick-${tick}`,
      left: `${Math.min((tick / total) * 100, 100)}%`,
      label: `${Math.floor(tick / 1000)}s`,
    })
  }
  return {
    rows: [
      { label: "模型", kind: "model", bars: spans.filter((s) => s.kind === "model").map(bar) },
      { label: "工具", kind: "tool", bars: spans.filter((s) => s.kind === "tool").map(bar) },
    ],
    ticks,
  }
})

function duration(span: ReportSpan): string {
  const value = Math.round((span.end_ms - span.start_ms) * 10) / 10
  return `${value} ms`
}
</script>

<template>
  <div>
    <div v-if="timeline" class="rv-timeline">
      <div v-for="row in timeline.rows" :key="row.kind" class="rv-timeline__row">
        <span class="rv-timeline__label">{{ row.label }}</span>
        <div class="rv-timeline__track">
          <AppTooltip v-for="bar in row.bars" :key="bar.key" :content="bar.title">
            <span
              class="rv-timeline__bar"
              :class="`is-${row.kind}`"
              :style="{ left: bar.left, width: bar.width }"
            />
          </AppTooltip>
        </div>
      </div>
      <div class="rv-timeline__axis">
        <span></span>
        <div class="rv-timeline__ticks">
          <span
            v-for="tick in timeline.ticks"
            :key="tick.key"
            class="rv-timeline__tick"
            :style="{ left: tick.left }"
            >{{ tick.label }}</span
          >
        </div>
      </div>
    </div>
    <p v-else class="rv-timeline__empty">本次运行没有可展示的时间轴。</p>

    <div class="rv-calls">
      <div v-for="(span, si) in part.spans" :key="si" class="rv-call">
        <button type="button" class="rv-call__head" @click="emit('open', span)">
          <span class="rv-badge" :class="`is-${span.kind}`">{{
            span.kind === "tool" ? "工具" : "模型"
          }}</span>
          <span class="rv-call__name">{{ span.name }}</span>
          <span class="rv-call__meta">第 {{ span.round }} 轮 · {{ duration(span) }}</span>
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.rv-timeline {
  margin-bottom: var(--app-space-md);
}

.rv-timeline__empty {
  margin: 0 0 var(--app-space-md);
  font-size: var(--app-size-md);
  color: var(--rv-text-2);
}

.rv-timeline__row {
  display: grid;
  grid-template-columns: var(--rv-timeline-label-w) 1fr;
  gap: var(--app-space-sm);
  align-items: center;
  margin-bottom: var(--app-space-xs);
}

.rv-timeline__label {
  font-size: var(--app-size-xs);
  color: var(--rv-text-2);
  text-align: right;
}

.rv-timeline__track {
  position: relative;
  height: var(--rv-track-h);
  background: var(--rv-surface-2);
  border: var(--rv-border-inner) solid var(--rv-line);
  border-radius: var(--app-radius-sm);
}

.rv-timeline__bar {
  position: absolute;
  top: var(--rv-track-inset);
  bottom: var(--rv-track-inset);
  border: var(--rv-border-inner) solid var(--rv-line);
  border-radius: var(--app-radius-sm);
}

.rv-timeline__bar.is-model {
  background: var(--c-ai);
}

.rv-timeline__bar.is-tool {
  background: var(--c-case);
}

.rv-timeline__axis {
  display: grid;
  grid-template-columns: var(--rv-timeline-label-w) 1fr;
  gap: var(--app-space-sm);
}

.rv-timeline__ticks {
  position: relative;
  height: var(--rv-axis-h);
  font-family: var(--app-font-mono);
  font-size: var(--app-size-xs);
  color: var(--rv-text-2);
}

.rv-timeline__tick {
  position: absolute;
  transform: translateX(-50%);
  white-space: nowrap;
}

.rv-calls {
  border: var(--rv-border) solid var(--rv-line);
  border-radius: var(--app-radius-md);
  overflow: hidden;
}

.rv-call {
  border-bottom: var(--rv-border-inner) solid var(--rv-line);
}

.rv-call:last-child {
  border-bottom: 0;
}

.rv-call__head {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  width: 100%;
  padding: var(--app-space-sm) var(--app-space-md);
  border: 0;
  background: none;
  color: var(--rv-text);
  font-family: inherit;
  text-align: left;
  cursor: pointer;
}

.rv-call__head:hover {
  background: var(--rv-surface-2);
}

.rv-badge {
  padding: 0 var(--app-space-sm);
  border: var(--rv-border-inner) solid var(--rv-line);
  border-radius: var(--app-radius-pill);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-bold);
}

.rv-badge.is-tool {
  background: var(--c-case);
}

.rv-badge.is-model {
  background: var(--c-ai);
}

.rv-call__name {
  font-family: var(--app-font-mono);
  font-size: var(--app-size-md);
}

.rv-call__meta {
  margin-left: auto;
  font-family: var(--app-font-mono);
  font-size: var(--app-size-xs);
  color: var(--rv-text-2);
}
</style>
