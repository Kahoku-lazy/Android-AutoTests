<script setup lang="ts">
import { computed, nextTick, onMounted, onUpdated } from "vue"
import AppTooltip from "./AppTooltip.vue"
import { sketchToneAt } from "@/shared/helpers/sketchCard"

const DEFAULT_TONE = "var(--c-dashboard)"

const props = withDefaults(
  defineProps<{
    title: string
    description?: string
    meta?: string

    icon?: string

    tone?: string

    deletable?: boolean
    deleteLabel?: string
    editable?: boolean
    editLabel?: string

    seed?: number
  }>(),
  {
    description: "",
    meta: "",
    icon: "layers",
    deletable: false,
    deleteLabel: "删除",
    editable: false,
    editLabel: "编辑",
  },
)

const emit = defineEmits<{
  activate: [e: MouseEvent | KeyboardEvent]
  delete: [e: MouseEvent]
  edit: [e: MouseEvent]
}>()

const resolvedTone = computed(() => {
  if (props.tone) return props.tone
  if (props.seed !== undefined && props.seed !== null) return sketchToneAt(props.seed)
  return DEFAULT_TONE
})

const rootStyle = computed(() => ({
  "--sketch-accent": resolvedTone.value,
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

function onEdit(e: MouseEvent) {
  e.stopPropagation()
  emit("edit", e)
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
    <div v-if="deletable || editable" class="sketch-card__actions">
      <AppTooltip v-if="editable" :content="editLabel">
        <button type="button" class="sketch-card__edit" :aria-label="editLabel" @click="onEdit">
          <i data-lucide="pencil" aria-hidden="true"></i>
        </button>
      </AppTooltip>
      <AppTooltip v-if="deletable" :content="deleteLabel">
        <button type="button" class="sketch-card__kill" :aria-label="deleteLabel" @click="onDelete">
          <i data-lucide="trash-2" aria-hidden="true"></i>
        </button>
      </AppTooltip>
    </div>
    <div class="sketch-card__head">
      <div class="sketch-card__icon" aria-hidden="true">
        <slot name="icon">
          <i :data-lucide="icon"></i>
        </slot>
      </div>
      <AppTooltip :content="title" :disabled="!title">
        <h3 class="sketch-card__title">{{ title }}</h3>
      </AppTooltip>
    </div>
    <AppTooltip v-if="description" :content="description">
      <p class="sketch-card__desc">{{ description }}</p>
    </AppTooltip>
    <p v-else class="sketch-card__desc is-muted">暂无描述</p>
    <span v-if="meta" class="sketch-card__pg">{{ meta }}</span>
  </article>
</template>

<style scoped>
.sketch-card {
  --sketch-accent: var(--comp-sketch-accent);
  position: relative;
  width: 100%;
  min-height: var(--px-168);
  padding: var(--app-space-md) var(--app-space-md) var(--px-28);
  text-align: left;
  cursor: pointer;
  background: var(--comp-card-bg);
  border: var(--comp-card-border);
  border-radius: var(--comp-card-radius);
  box-shadow: var(--comp-card-shadow);
  transform: none;
  font-family: var(--app-font-card);
  font-synthesis: weight;
  transition: border-color var(--app-duration) var(--app-ease);
}

.sketch-card:hover {
  border-color: var(--comp-control-line);
}

.sketch-card:focus-visible {
  border-color: var(--comp-control-line-strong);
  outline: var(--size-stroke-base) solid var(--comp-control-line-strong);
  outline-offset: 3px;
}

.sketch-card__head {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  margin-bottom: var(--app-space-10);
  padding-right: var(--px-60);
}

.sketch-card__icon {
  width: var(--px-34);
  height: var(--px-34);
  flex: 0 0 auto;
  display: grid;
  place-items: center;
  border: var(--px-1) solid var(--color-blue-82-s98-fill-ui);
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
  min-width: 0;
  margin: 0;
  overflow: hidden;
  font-family: var(--app-font-card-title);
  font-size: var(--app-size-lg);
  font-weight: var(--app-font-weight-semibold);
  letter-spacing: var(--tracking-tight);
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--app-text-primary);
}

.sketch-card__desc {
  margin: 0;
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-snug);
  color: var(--app-text-secondary);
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
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-secondary);
}

.sketch-card__actions {
  position: absolute;
  top: var(--app-space-xs);
  right: var(--app-space-xs);
  display: flex;
  align-items: center;
  gap: var(--app-space-xs);
}

.sketch-card__edit,
.sketch-card__kill {
  width: var(--px-26);
  height: var(--px-24);
  display: grid;
  place-items: center;
  border-radius: var(--app-radius-sm);
  cursor: pointer;
}

.sketch-card__edit {
  border: var(--size-stroke-hairline) solid var(--app-border-strong);
  background: var(--color-white-100-s00-fill-ui);
  color: var(--app-text-primary);
}

.sketch-card__edit :deep(svg) {
  width: var(--px-14);
  height: var(--px-14);
  stroke: var(--ink);
  color: var(--app-text-primary);
}

.sketch-card__kill {
  border: var(--size-stroke-hairline) solid var(--app-status-danger-text);
  background: var(--app-status-danger-text);
  color: var(--color-white-100-s00-fill-ui);
}

.sketch-card__kill :deep(svg) {
  width: var(--px-14);
  height: var(--px-14);
  stroke: var(--color-white-100-s00-fill-ui);
  color: var(--color-white-100-s00-fill-ui);
}

.sketch-card__edit:hover {
  background: var(--app-highlight);
}

.sketch-card__kill:hover {
  background: var(--c-runner);
  border-color: var(--c-runner);
}
</style>
