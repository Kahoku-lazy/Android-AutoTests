<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import type { ReportFrame } from "./frames"

const props = defineProps<{
  frame: ReportFrame
  urlFor: (key: string) => string
  marks: boolean
}>()

const emit = defineEmits<{ zoom: [src: string] }>()

const host = ref<HTMLElement | null>(null)
const visible = ref(false)
let observer: IntersectionObserver | null = null

const src = computed(() => (visible.value ? props.urlFor(props.frame.shotKey) : ""))

const mark = computed(() => (props.marks ? props.frame.mark : null))

onMounted(() => {
  if (typeof IntersectionObserver === "undefined" || !host.value) {
    visible.value = true
    return
  }
  observer = new IntersectionObserver(
    (entries) => {
      if (entries.some((entry) => entry.isIntersecting)) {
        visible.value = true
        observer?.disconnect()
        observer = null
      }
    },
    { rootMargin: "240px 0px" },
  )
  observer.observe(host.value)
})

onBeforeUnmount(() => {
  observer?.disconnect()
  observer = null
})
</script>

<template>
  <article ref="host" class="frame" :class="{ 'is-verify': frame.verify }">
    <header class="frame__head">
      <span class="frame__title">{{ frame.intent }}</span>
      <ControlChip v-if="frame.verify" variant="type" tone="success" label="验收" />
    </header>

    <div class="frame__shot">
      <img
        v-if="src"
        class="frame__image"
        :src="src"
        :alt="frame.verify ? '验收截图' : '执行截图'"
        @click="emit('zoom', src)"
      />
      <span v-else class="frame__pending">截图加载中…</span>

      <svg
        v-if="mark"
        class="frame__mark"
        viewBox="0 0 100 100"
        preserveAspectRatio="none"
        aria-hidden="true"
      >
        <template v-if="mark.kind === 'swipe'">
          <line
            class="frame__line-mark"
            :x1="mark.x * 100"
            :y1="mark.y * 100"
            :x2="mark.x2 * 100"
            :y2="mark.y2 * 100"
          />
          <circle class="frame__dot" :cx="mark.x * 100" :cy="mark.y * 100" r="2.6" />
          <circle class="frame__ring" :cx="mark.x2 * 100" :cy="mark.y2 * 100" r="3.4" />
        </template>
        <template v-else>
          <circle class="frame__dot" :cx="mark.x * 100" :cy="mark.y * 100" r="2.6" />
          <circle class="frame__ring" :cx="mark.x * 100" :cy="mark.y * 100" r="5.4" />
        </template>
      </svg>
    </div>

    <p class="frame__line">
      <b>{{ frame.verify ? "断言" : "输出" }}</b>
      <span>{{ frame.verify ? frame.assertion || "—" : frame.output }}</span>
    </p>
    <p class="frame__line frame__line--muted">
      <b>{{ frame.verify ? "结论" : "Think" }}</b>
      <span>{{ frame.verify ? "通过 · 无 bbox 可画框" : frame.think || "—" }}</span>
    </p>

    <div class="frame__tools">
      <ControlChip variant="type" tone="neutral" :label="frame.tool" />
      <ControlChip v-if="frame.actionTool" variant="type" tone="info" :label="frame.actionTool" />
    </div>
  </article>
</template>

<style scoped>
.frame {
  display: flex;
  flex-direction: column;
  min-width: 0;
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: var(--app-radius-sm);
  background: var(--app-bg-card);
  overflow: hidden;
}

.frame.is-verify {
  border-color: var(--app-status-success-text);
}

.frame__head {
  display: flex;
  align-items: center;
  gap: var(--app-space-xs);
  padding: var(--app-space-xs) var(--app-space-sm);
  border-bottom: var(--size-stroke-hairline) solid var(--app-border-subtle);
}

.frame__title {
  flex: 1 1 auto;
  min-width: 0;
  margin: 0;
  overflow: hidden;
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-bold);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.frame__shot {
  position: relative;
  line-height: 0;
  background: var(--app-bg-subtle);
}

.frame__image {
  display: block;
  width: 100%;
  cursor: zoom-in;
}

.frame__pending {
  display: block;
  padding: var(--app-space-lg) 0;
  color: var(--app-text-tertiary);
  font-size: var(--app-size-xs);
  line-height: var(--app-line-height-snug);
  text-align: center;
}

.frame__mark {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.frame__dot {
  fill: var(--app-status-danger-text);
}

.frame__ring {
  fill: none;
  stroke: var(--app-status-danger-text);
  stroke-width: 0.9;
}

.frame__line-mark {
  stroke: var(--app-status-danger-text);
  stroke-width: 1;
  stroke-dasharray: 2 1.4;
}

.frame__line {
  display: flex;
  gap: var(--app-space-xs);
  margin: 0;
  padding: var(--app-space-xs) var(--app-space-sm) 0;
  font-size: var(--app-size-xs);
  line-height: var(--app-line-height-snug);
}

.frame__line b {
  flex: none;
  color: var(--app-text-tertiary);
  font-weight: var(--app-font-weight-regular);
}

.frame__line span {
  min-width: 0;
  overflow-wrap: anywhere;
}

.frame__line--muted {
  padding-bottom: var(--app-space-xs);
  border-bottom: var(--size-stroke-hairline) solid var(--app-border-subtle);
  color: var(--app-text-secondary);
}

.frame__tools {
  display: flex;
  flex-wrap: wrap;
  gap: var(--app-space-2);
  padding: var(--app-space-xs) var(--app-space-sm) var(--app-space-sm);
}
</style>
