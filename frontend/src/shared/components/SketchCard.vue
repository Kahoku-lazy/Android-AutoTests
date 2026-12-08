<script setup lang="ts">
import { computed, nextTick, onMounted, onUpdated } from "vue"
import AppTooltip from "./AppTooltip.vue"
import { sketchTiltAt, sketchToneAt } from "@/shared/helpers/sketchCard"

const DEFAULT_TONE = "var(--c-dashboard)"
const DEFAULT_TILT = -1.2

const props = withDefaults(
  defineProps<{
    title: string
    description?: string
    meta?: string

    icon?: string

    tone?: string

    tilt?: number
    deletable?: boolean
    deleteLabel?: string

    seed?: number
  }>(),
  {
    description: "",
    meta: "",
    icon: "layers",
    deletable: false,
    deleteLabel: "删除",
  },
)

const emit = defineEmits<{
  activate: [e: MouseEvent | KeyboardEvent]
  delete: [e: MouseEvent]
}>()

const resolvedTone = computed(() => {
  if (props.tone) return props.tone
  if (props.seed !== undefined && props.seed !== null) return sketchToneAt(props.seed)
  return DEFAULT_TONE
})

const resolvedTilt = computed(() => {
  if (props.tilt !== undefined && props.tilt !== null) return props.tilt
  if (props.seed !== undefined && props.seed !== null) return sketchTiltAt(props.seed)
  return DEFAULT_TILT
})

const rootStyle = computed(() => ({
  "--sketch-accent": resolvedTone.value,
  "--sketch-tilt": `${resolvedTilt.value}deg`,
}))

function refreshIcons() {
  if (props.icon && window.lucide) window.lucide.createIcons()
}

onMounted(async () => {
  await nextTick()
  refreshIcons()
})

onUpdated(async () => {
  await nextTick()
  refreshIcons()
})

function onActivate(e: MouseEvent | KeyboardEvent) {
  emit("activate", e)
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === "Enter" || e.key === " ") {
    e.preventDefault()
    onActivate(e)
  }
}

function onDelete(e: MouseEvent) {
  e.stopPropagation()
  emit("delete", e)
}
</script>

<template>
  <article
    class="sketch-card"
    :style="rootStyle"
    role="button"
    tabindex="0"
    @click="onActivate"
    @keydown="onKeydown"
  >
    <AppTooltip v-if="deletable" :content="deleteLabel">
      <button type="button" class="sketch-card__kill" :aria-label="deleteLabel" @click="onDelete">
        ×
      </button>
    </AppTooltip>
    <div class="sketch-card__icon" aria-hidden="true">
      <slot name="icon">
        <i :data-lucide="icon"></i>
      </slot>
    </div>
    <h3 class="sketch-card__title">{{ title }}</h3>
    <p v-if="description" class="sketch-card__desc">{{ description }}</p>
    <p v-else class="sketch-card__desc is-muted">暂无描述</p>
    <span v-if="meta" class="sketch-card__pg">{{ meta }}</span>
  </article>
</template>

<style scoped>
.sketch-card {
  --sketch-accent: var(--comp-sketch-accent);
  --sketch-tilt: var(--comp-sketch-tilt);
  position: relative;
  width: 100%;
  min-height: var(--px-168);
  padding: var(--app-space-md) var(--app-space-md) var(--px-28);
  text-align: left;
  cursor: pointer;
  background: var(--color-lime-94-s48-fill-ui);
  border: var(--size-stroke-hairline) solid var(--ink);
  border-radius: 2px;
  box-shadow: 4px 4px 0 0 var(--sketch-accent);
  transform: rotate(var(--sketch-tilt));
  font-family: var(--app-font-card);
  font-synthesis: weight;
  transition:
    transform var(--app-duration) var(--app-ease),
    box-shadow var(--app-duration) var(--app-ease);
}

.sketch-card:hover,
.sketch-card:focus-visible {
  transform: rotate(0deg) translate(-1px, -1px);
  box-shadow: 5px 5px 0 0 var(--sketch-accent);
  outline: none;
}

.sketch-card:focus-visible {
  outline: var(--size-stroke-base) solid var(--app-highlight);
  outline-offset: 3px;
}

.sketch-card__icon {
  width: var(--px-34);
  height: var(--px-34);
  margin-bottom: var(--app-space-10);
  display: grid;
  place-items: center;
  border: var(--size-stroke-sketch) solid var(--ink);
  background: var(--sketch-accent);
  color: var(--app-text-primary);
}

.sketch-card__icon :deep(svg) {
  width: var(--px-16);
  height: var(--px-16);
  stroke-width: 2.4;
  stroke: var(--ink);
  color: var(--app-text-primary);
}

.sketch-card__title {
  margin: 0 0 var(--app-space-6);
  font-family: var(--app-font-card-title);
  font-size: var(--app-size-md);
  font-weight: var(--app-font-weight-heavy);
  letter-spacing: var(--tracking-tight);
  color: var(--app-text-primary);
}

.sketch-card__desc {
  margin: 0;
  font-size: var(--app-size-sm);
  line-height: var(--app-line-height-snug);
  opacity: 0.88;
  color: var(--app-text-primary);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.sketch-card__desc.is-muted {
  font-style: italic;
  opacity: 0.5;
}

.sketch-card__pg {
  position: absolute;
  right: 12px;
  bottom: 10px;
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-bold);
  opacity: 0.45;
  color: var(--app-text-primary);
}

.sketch-card__kill {
  position: absolute;
  top: 8px;
  right: 8px;
  width: var(--px-26);
  height: var(--px-22);
  display: grid;
  place-items: center;
  border: var(--size-stroke-hairline) solid var(--ink);
  background: transparent;
  color: var(--app-text-primary);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-heavy);
  opacity: 0.45;
  cursor: pointer;
}

.sketch-card__kill:hover {
  background: var(--app-marker-red);
  color: var(--color-white-100-s00-fill-ui);
  opacity: 1;
  border-style: solid;
}

@media (prefers-reduced-motion: reduce) {
  .sketch-card {
    transform: none;
    transition: none;
  }
  .sketch-card:hover,
  .sketch-card:focus-visible {
    transform: none;
  }
}
</style>
