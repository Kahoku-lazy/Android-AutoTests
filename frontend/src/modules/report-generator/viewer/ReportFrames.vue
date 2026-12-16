<script setup lang="ts">
import { computed, ref } from "vue"
import OrdinalMark from "@/shared/components/OrdinalMark.vue"
import FrameCard from "./FrameCard.vue"
import FrameDetail from "./FrameDetail.vue"
import { buildPhaseScreenshots, type ReportFrame } from "./frames"
import type { ReportPhase, ReportStep } from "../types"

const props = defineProps<{
  phases: ReportPhase[]
  steps: ReportStep[]
  urlFor: (key: string) => string
}>()

const rows = computed(() => buildPhaseScreenshots(props.phases || [], props.steps || []))
const total = computed(() => rows.value.reduce((sum, row) => sum + row.frames.length, 0))
const marks = ref(true)
const selected = ref<ReportFrame | null>(null)
const collapsed = ref<Set<number>>(new Set())

function isCollapsed(index: number): boolean {
  return collapsed.value.has(index)
}

function toggle(index: number): void {
  const next = new Set(collapsed.value)
  if (next.has(index)) next.delete(index)
  else next.add(index)
  collapsed.value = next
}

function collapseAll(): void {
  collapsed.value = new Set(rows.value.map((row) => row.index))
}

function expandAll(): void {
  collapsed.value = new Set()
}
</script>

<template>
  <div class="rv-frames">
    <svg class="rv-frames__defs" aria-hidden="true">
      <defs>
        <marker
          id="rv-frame-arrow"
          markerWidth="6"
          markerHeight="6"
          refX="4"
          refY="3"
          orient="auto"
        >
          <path d="M0 0 L6 3 L0 6 z" fill="currentColor" />
        </marker>
      </defs>
    </svg>

    <div class="rv-frames__tools">
      <span class="rv-frames__legend"><i class="is-dot"></i>点按位置</span>
      <span class="rv-frames__legend"><i class="is-ring"></i>滑动终点</span>
      <span class="rv-frames__legend"><i class="is-verify"></i>验收截图</span>
      <span class="rv-frames__count">共 {{ total }} 张 · 按子目标与模型执行顺序</span>
      <button type="button" class="rv-frames__toggle" @click="collapseAll">全部收起</button>
      <button type="button" class="rv-frames__toggle" @click="expandAll">全部展开</button>
      <button type="button" class="rv-frames__toggle" :aria-pressed="marks" @click="marks = !marks">
        标注：{{ marks ? "开" : "关" }}
      </button>
    </div>

    <p v-if="!rows.length" class="rv-state">本次执行没有截图。</p>
    <template v-else>
      <section v-for="row in rows" :key="row.index" class="rv-frames__group">
        <button
          type="button"
          class="rv-frames__group-head"
          :aria-expanded="!isCollapsed(row.index)"
          :aria-controls="`rv-frames-group-${row.index}`"
          @click="toggle(row.index)"
        >
          <span class="rv-frames__caret" aria-hidden="true">{{
            isCollapsed(row.index) ? "▸" : "▾"
          }}</span>
          <OrdinalMark :value="row.index + 1" label="子目标" />
          <span class="rv-frames__group-name">{{ row.name }}</span>
          <span class="rv-frames__group-count">{{ row.frames.length }} 张截图</span>
        </button>
        <div
          v-if="!isCollapsed(row.index)"
          :id="`rv-frames-group-${row.index}`"
          class="rv-frames__grid"
        >
          <FrameCard
            v-for="frame in row.frames"
            :key="frame.id"
            :frame="frame"
            :url-for="urlFor"
            :marks="marks"
            @select="selected = $event"
          />
        </div>
      </section>
    </template>

    <FrameDetail
      v-if="selected"
      :frame="selected"
      :url-for="urlFor"
      :marks="marks"
      @close="selected = null"
    />
  </div>
</template>

<style scoped>
.rv-frames__defs {
  position: absolute;
  width: 0;
  height: 0;
  overflow: hidden;
}

.rv-frames__defs path {
  fill: var(--app-status-danger-text);
}

.rv-frames__tools {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--app-space-sm);
  margin-bottom: var(--app-space-sm);
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
}

.rv-frames__legend {
  display: inline-flex;
  align-items: center;
  gap: var(--app-space-2);
}

.rv-frames__legend i {
  display: inline-block;
  width: var(--px-10);
  height: var(--px-10);
  border-radius: 50%;
  background: var(--app-status-danger-text);
}

.rv-frames__legend i.is-ring {
  background: none;
  border: var(--size-stroke-base) solid var(--app-status-danger-text);
}

.rv-frames__legend i.is-verify {
  width: var(--px-12);
  height: var(--px-12);
  border: var(--size-stroke-base) solid var(--app-status-success-text);
  border-radius: var(--px-2);
  background: none;
}

.rv-frames__count {
  margin-left: auto;
  color: var(--app-text-tertiary);
}

.rv-frames__toggle {
  padding: var(--app-space-2) var(--app-space-sm);
  border: var(--size-stroke-base) solid var(--app-border-strong);
  border-radius: var(--app-radius-sm);
  background: var(--app-bg-card);
  color: var(--app-text-primary);
  font-family: inherit;
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  cursor: pointer;
}

.rv-frames__group {
  margin-bottom: var(--app-space-lg);
}

.rv-frames__group-head {
  display: flex;
  align-items: center;
  gap: var(--app-space-xs);
  width: 100%;
  margin: 0 0 var(--app-space-sm);
  padding: 0 0 var(--app-space-xs);
  border: 0;
  border-bottom: var(--size-stroke-base) solid var(--app-border-strong);
  background: none;
  color: var(--app-text-primary);
  font-family: inherit;
  text-align: left;
  cursor: pointer;
}

.rv-frames__caret {
  flex: none;
  width: var(--px-12);
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
  text-align: center;
}

.rv-frames__group-name {
  flex: 1 1 auto;
  min-width: 0;
  font-size: var(--app-size-md);
  line-height: var(--app-line-height-snug);
  overflow-wrap: anywhere;
}

.rv-frames__group-count {
  flex: none;
  color: var(--app-text-tertiary);
  font-size: var(--app-size-14);
}

.rv-frames__grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: var(--app-space-sm);
}

@media (max-width: 1500px) {
  .rv-frames__grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}

@media (max-width: 1100px) {
  .rv-frames__grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 900px) {
  .rv-frames__grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
