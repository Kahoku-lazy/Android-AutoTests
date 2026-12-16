<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, useTemplateRef } from "vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import type { ReportFrame } from "./frames"

const props = defineProps<{
  frame: ReportFrame
  urlFor: (key: string) => string
  marks: boolean
}>()

const emit = defineEmits<{ close: [] }>()

const closeBtn = useTemplateRef<HTMLButtonElement>("closeBtn")
let lastFocused: HTMLElement | null = null

const src = computed(() => props.urlFor(props.frame.shotKey))
const mark = computed(() => (props.marks ? props.frame.mark : null))
const stepLabel = computed(() => {
  const parts = [
    props.frame.stepIndex ? `#${props.frame.stepIndex}` : "",
    props.frame.phaseName || "",
    props.frame.label || props.frame.role || "",
  ].filter(Boolean)
  return parts.join(" · ")
})
const rows = computed(() => {
  const values = [
    { key: "意图", value: props.frame.intent || "—" },
    {
      key: props.frame.verify ? "断言" : "输出",
      value: props.frame.verify ? props.frame.assertion || "—" : props.frame.output,
    },
    {
      key: props.frame.verify ? "结论" : "Think",
      value: props.frame.verify ? "通过 · 无 bbox 可画框" : props.frame.think || "—",
    },
  ]
  if (stepLabel.value) values.unshift({ key: "步骤", value: stepLabel.value })
  return values
})

function onKeydown(event: KeyboardEvent): void {
  if (event.key === "Escape") emit("close")
}

onMounted(() => {
  lastFocused = document.activeElement instanceof HTMLElement ? document.activeElement : null
  document.addEventListener("keydown", onKeydown)
  document.body.style.overflow = "hidden"
  closeBtn.value?.focus()
})

onBeforeUnmount(() => {
  document.removeEventListener("keydown", onKeydown)
  document.body.style.overflow = ""
  lastFocused?.focus()
})
</script>

<template>
  <div
    class="frame-detail"
    role="dialog"
    aria-modal="true"
    aria-label="截图详情"
    @click.self="emit('close')"
  >
    <div class="frame-detail__box">
      <div class="frame-detail__shot">
        <img v-if="src" class="frame-detail__image" :src="src" alt="截图详情" />
        <span v-else class="frame-detail__pending">截图加载中…</span>
        <svg
          v-if="mark"
          class="frame-detail__mark"
          viewBox="0 0 100 100"
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          <template v-if="mark.kind === 'swipe'">
            <line
              class="frame-detail__line"
              :x1="mark.x * 100"
              :y1="mark.y * 100"
              :x2="mark.x2 * 100"
              :y2="mark.y2 * 100"
              marker-end="url(#rv-frame-arrow)"
            />
            <circle class="frame-detail__dot" :cx="mark.x * 100" :cy="mark.y * 100" r="1.8" />
            <circle class="frame-detail__ring" :cx="mark.x2 * 100" :cy="mark.y2 * 100" r="2.4" />
          </template>
          <template v-else>
            <circle class="frame-detail__dot" :cx="mark.x * 100" :cy="mark.y * 100" r="1.8" />
            <circle class="frame-detail__ring" :cx="mark.x * 100" :cy="mark.y * 100" r="3.6" />
          </template>
        </svg>
      </div>

      <aside class="frame-detail__meta">
        <div class="frame-detail__head">
          <ControlChip variant="type" tone="neutral" :label="frame.tool" />
          <ControlChip
            v-if="frame.actionTool"
            variant="type"
            tone="info"
            :label="frame.actionTool"
          />
          <button
            ref="closeBtn"
            type="button"
            class="frame-detail__close"
            aria-label="关闭"
            @click="emit('close')"
          >
            ✕
          </button>
        </div>
        <dl class="frame-detail__rows">
          <template v-for="row in rows" :key="row.key">
            <dt>{{ row.key }}</dt>
            <dd>{{ row.value }}</dd>
          </template>
        </dl>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.frame-detail {
  position: fixed;
  inset: 0;
  z-index: var(--z-modal);
  display: grid;
  place-items: center;
  padding: var(--app-space-lg);
  background: color-mix(in srgb, var(--ink) 62%, transparent);
}

.frame-detail__box {
  display: grid;
  grid-template-columns: auto minmax(var(--px-280), var(--px-360));
  gap: var(--app-space-md);
  max-width: 92vw;
  max-height: 92vh;
  padding: var(--app-space-sm);
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: var(--app-radius-md);
  background: var(--app-bg-card);
}

.frame-detail__shot {
  position: relative;
  min-height: 0;
  line-height: 0;
  overflow: auto;
}

.frame-detail__image {
  display: block;
  max-width: 62vw;
  max-height: 84vh;
  border-radius: var(--app-radius-sm);
}

.frame-detail__pending {
  display: block;
  padding: var(--app-space-xl);
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
  line-height: var(--app-line-height-snug);
}

.frame-detail__mark {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.frame-detail__dot {
  fill: var(--app-status-danger-text);
}

.frame-detail__ring {
  fill: none;
  stroke: var(--app-status-danger-text);
  stroke-width: 0.5;
}

.frame-detail__line {
  stroke: var(--app-status-danger-text);
  stroke-width: 0.6;
  stroke-dasharray: 1.2 0.8;
}

.frame-detail__meta {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-sm);
  min-height: 0;
  overflow: auto;
}

.frame-detail__head {
  display: flex;
  align-items: center;
  gap: var(--app-space-xs);
}

.frame-detail__close {
  margin-left: auto;
  width: var(--px-26);
  height: var(--px-26);
  border: var(--size-stroke-base) solid var(--app-border-strong);
  border-radius: var(--app-radius-sm);
  background: var(--app-bg-card);
  color: var(--app-text-primary);
  font-family: inherit;
  cursor: pointer;
}

.frame-detail__rows {
  display: grid;
  gap: var(--app-space-xs);
  margin: 0;
}

.frame-detail__rows dt {
  color: var(--app-text-tertiary);
  font-size: var(--app-size-14);
}

.frame-detail__rows dd {
  margin: 0 0 var(--app-space-xs);
  font-size: var(--app-size-14);
  line-height: var(--app-line-height-snug);
  overflow-wrap: anywhere;
}
</style>
