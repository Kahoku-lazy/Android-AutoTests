<script setup lang="ts">
import { computed, ref } from "vue"
import type { ReportStep } from "../types"

const props = defineProps<{
  step: ReportStep
  urlFor: (key: string) => string
}>()

const emit = defineEmits<{ zoom: [src: string] }>()

const open = ref(false)
const tilt = computed(() => ["-0.6deg", "0.8deg", "-1.1deg", "1.2deg"][(props.step.index - 1) % 4])
const accent = computed(() => (props.step.index % 2 ? "var(--c-case)" : "var(--c-workflow)"))
const failed = computed(() => {
  const state = String(props.step.state || "").toLowerCase()
  return state !== "" && state !== "success" && state !== "ok"
})
const duration = computed(() => {
  const value = Number(props.step.span_ms || 0)
  return value > 0 ? `${value} ms` : ""
})
</script>

<template>
  <article class="rv-card">
    <button
      type="button"
      class="rv-card__head"
      :class="{ 'is-failed': failed }"
      :style="{ 'transform': `rotate(${tilt})`, '--rv-accent': accent }"
      :aria-expanded="open ? 'true' : 'false'"
      @click="open = !open"
    >
      <span class="rv-caret" aria-hidden="true">{{ open ? "▾" : "▸" }}</span>
      <span class="rv-card__no">{{ step.index }}</span>
      <span class="rv-card__tool">{{ step.tool }}</span>
      <span class="rv-card__meta">{{ failed ? step.state : duration }}</span>
    </button>

    <div v-if="open" class="rv-card__body">
      <p v-if="step.note" class="rv-note">{{ step.note }}</p>
      <div v-if="step.input && step.input !== '{}'" class="rv-code">
        <b>入参</b>{{ step.input }}
      </div>
      <div v-if="step.output" class="rv-code"><b>结果</b>{{ step.output }}</div>
      <div v-if="step.images.length" class="rv-shots">
        <template v-for="image in step.images" :key="image.key">
          <img
            v-if="urlFor(image.key)"
            class="rv-shot"
            :src="urlFor(image.key)"
            :alt="`第 ${step.index} 步截图`"
            role="button"
            tabindex="0"
            @click="emit('zoom', urlFor(image.key))"
            @keydown.enter.prevent="emit('zoom', urlFor(image.key))"
          />
          <span v-else class="rv-shot rv-shot--pending">截图加载中…</span>
        </template>
      </div>
    </div>
  </article>
</template>

<style scoped>
.rv-card {
  margin-bottom: var(--app-space-sm);
  background: var(--app-bg-card);
  border: var(--size-stroke-sketch) solid var(--ink);
  border-radius: var(--app-radius-md);
  box-shadow: var(--app-shadow-sm);
}

.rv-card__head {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  width: 100%;
  padding: var(--app-space-sm) var(--app-space-md);
  border: 0;
  background: none;
  color: var(--app-text-primary);
  font-family: inherit;
  font-size: var(--app-size-md);
  text-align: left;
  cursor: pointer;
  border-left: 4px solid var(--rv-accent);
  border-radius: var(--app-radius-md);
}

.rv-card__head:hover {
  background: var(--app-bg-subtle);
}

.rv-card__head.is-failed {
  border-left-color: var(--app-status-danger-text);
}

.rv-caret {
  flex: 0 0 auto;
  width: var(--px-12);
  text-align: center;
  font-size: var(--app-size-xs);
  color: var(--app-text-secondary);
}

.rv-card__no {
  display: inline-grid;
  place-items: center;
  min-width: var(--px-26);
  padding: 0 var(--app-space-xs);
  background: var(--app-highlight);
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: var(--app-radius-sm);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-heavy);
}

.rv-card__tool {
  font-family: var(--app-font-mono);
  font-size: var(--app-size-md);
  font-weight: var(--app-font-weight-bold);
}

.rv-card__meta {
  margin-left: auto;
  font-family: var(--app-font-mono);
  font-size: var(--app-size-xs);
  color: var(--app-text-secondary);
}

.rv-card__body {
  padding: 0 var(--app-space-md) var(--app-space-md);
}

.rv-note {
  margin: var(--app-space-sm) 0;
  padding: var(--app-space-sm);
  background: var(--app-bg-subtle);
  border-left: 4px solid var(--c-case);
  border-radius: var(--app-radius-sm);
  font-size: var(--app-size-md);
  color: var(--app-text-primary);
}

.rv-code {
  margin: var(--app-space-sm) 0;
  padding: var(--app-space-sm);
  background: var(--app-bg-card);
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: var(--app-radius-sm);
  font-family: var(--app-font-mono);
  font-size: var(--app-size-xs);
  white-space: pre-wrap;
  word-break: break-all;
}

.rv-code b {
  margin-right: var(--app-space-xs);
  font-family: inherit;
  font-weight: var(--app-font-weight-heavy);
}

.rv-shots {
  display: flex;
  flex-wrap: wrap;
  gap: var(--app-space-sm);
  margin-top: var(--app-space-sm);
}

.rv-shot {
  display: block;
  max-width: var(--px-200);
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: var(--app-radius-sm);
}

.rv-shot--pending {
  padding: var(--app-space-sm);
  font-size: var(--app-size-xs);
  color: var(--app-text-secondary);
}
</style>
