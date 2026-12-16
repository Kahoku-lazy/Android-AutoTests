<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue"
import type { ReportFrame } from "./frames"

const props = defineProps<{
  frame: ReportFrame
  urlFor: (key: string) => string
  marks: boolean
}>()

const emit = defineEmits<{ select: [frame: ReportFrame] }>()

const host = ref<HTMLElement | null>(null)
const visible = ref(false)
let observer: IntersectionObserver | null = null

const src = computed(() => (visible.value ? props.urlFor(props.frame.shotKey) : ""))
const mark = computed(() => (props.marks ? props.frame.mark : null))
const caption = computed(() => {
  const step = props.frame.stepIndex ? `#${props.frame.stepIndex} ` : ""
  return `${step}${props.frame.intent}`
})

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
  <button
    ref="host"
    type="button"
    class="frame"
    :class="{ 'is-verify': frame.verify }"
    :aria-label="`打开截图：${caption}`"
    @click="emit('select', frame)"
  >
    <span class="frame__shot">
      <img v-if="src" class="frame__image" :src="src" alt="" />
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
            marker-end="url(#rv-frame-arrow)"
          />
          <circle class="frame__dot" :cx="mark.x * 100" :cy="mark.y * 100" r="2.6" />
          <circle class="frame__ring" :cx="mark.x2 * 100" :cy="mark.y2 * 100" r="3.4" />
        </template>
        <template v-else>
          <circle class="frame__dot" :cx="mark.x * 100" :cy="mark.y * 100" r="2.6" />
          <circle class="frame__ring" :cx="mark.x * 100" :cy="mark.y * 100" r="5.4" />
        </template>
      </svg>
      <span v-if="frame.verify" class="frame__flag">验收</span>
    </span>
    <span class="frame__caption">{{ caption }}</span>
  </button>
</template>

<style scoped>
.frame {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-2);
  min-width: 0;
  padding: 0;
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: var(--app-radius-sm);
  background: var(--app-bg-card);
  font-family: inherit;
  text-align: left;
  cursor: zoom-in;
  overflow: hidden;
}

.frame.is-verify {
  border-color: var(--app-status-success-text);
}

.frame:hover {
  box-shadow: var(--px-2) var(--px-2) 0 0 var(--app-border-strong);
}

.frame__shot {
  position: relative;
  display: block;
  line-height: 0;
  background: var(--app-bg-subtle);
}

.frame__image {
  display: block;
  width: 100%;
}

.frame__pending {
  display: block;
  padding: var(--app-space-lg) 0;
  color: var(--app-text-tertiary);
  font-size: var(--app-size-14);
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

.frame__flag {
  position: absolute;
  top: var(--app-space-xs);
  right: var(--app-space-xs);
  padding: 0 var(--app-space-xs);
  border-radius: var(--px-2);
  background: var(--app-status-success-text);
  color: var(--app-bg-card);
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-snug);
}

.frame__caption {
  display: block;
  padding: 0 var(--app-space-xs) var(--app-space-xs);
  overflow: hidden;
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-snug);
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
