<script setup lang="ts">
import { computed, ref } from "vue"
import OrdinalMark from "@/shared/components/OrdinalMark.vue"
import FrameCard from "./FrameCard.vue"
import FrameDetail from "./FrameDetail.vue"
import { buildPhaseFrames, type ReportFrame } from "./frames"
import type { ReportPhase, ReportStep } from "../types"

const props = defineProps<{
  phases: ReportPhase[]
  steps: ReportStep[]
  urlFor: (key: string) => string
}>()

const rows = computed(() => buildPhaseFrames(props.phases || [], props.steps || []))

const firstPhase = computed(() => {
  const index = rows.value.findIndex((row) => row.exec.length > 0)
  return index >= 0 ? index : 0
})

const activePhase = ref(0)
const role = ref<"exec" | "verify">("exec")
const marks = ref(true)
const selected = ref<ReportFrame | null>(null)

const current = computed(() => rows.value[activePhase.value] || null)
const execCount = computed(() => current.value?.exec.length || 0)
const verifyCount = computed(() => current.value?.verify.length || 0)
const frames = computed(() =>
  role.value === "exec" ? current.value?.exec || [] : current.value?.verify || [],
)

function selectPhase(index: number): void {
  activePhase.value = index
  if (role.value === "exec" && execCount.value === 0 && verifyCount.value > 0) {
    role.value = "verify"
  }
}

function selectRole(next: "exec" | "verify"): void {
  role.value = next
}

activePhase.value = firstPhase.value
if ((rows.value[firstPhase.value]?.exec.length || 0) === 0) {
  role.value = "verify"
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

    <nav class="rv-frames__rail" aria-label="子目标">
      <button
        v-for="row in rows"
        :key="row.index"
        type="button"
        class="rv-frames__phase"
        :class="{ 'is-on': row.index === activePhase }"
        :aria-current="row.index === activePhase ? 'true' : 'false'"
        @click="selectPhase(row.index)"
      >
        <OrdinalMark :value="row.index + 1" label="子目标" />
        <span class="rv-frames__phase-name">{{ row.name }}</span>
        <span class="rv-frames__phase-count">{{ row.exec.length + row.verify.length }}</span>
      </button>
    </nav>

    <aside class="rv-frames__roles">
      <p class="rv-frames__label">执行 / 验收</p>
      <button
        type="button"
        class="rv-frames__role"
        :class="{ 'is-on': role === 'exec' }"
        :aria-pressed="role === 'exec'"
        @click="selectRole('exec')"
      >
        执行 <span>{{ execCount }}</span>
      </button>
      <button
        type="button"
        class="rv-frames__role"
        :class="{ 'is-on': role === 'verify' }"
        :aria-pressed="role === 'verify'"
        @click="selectRole('verify')"
      >
        验收 <span>{{ verifyCount }}</span>
      </button>
      <p class="rv-frames__note">执行帧带点/滑标注；验收帧只给截图与断言。</p>
    </aside>

    <section class="rv-frames__body">
      <div class="rv-frames__tools">
        <span class="rv-frames__legend"><i class="is-dot"></i>点按位置</span>
        <span class="rv-frames__legend"><i class="is-ring"></i>滑动终点</span>
        <span class="rv-frames__legend"><i class="is-verify"></i>验收帧</span>
        <button
          type="button"
          class="rv-frames__toggle"
          :aria-pressed="marks"
          @click="marks = !marks"
        >
          标注：{{ marks ? "开" : "关" }}
        </button>
      </div>

      <p v-if="!frames.length" class="rv-state">
        {{ role === "exec" ? "本子目标没有执行帧。" : "本子目标没有验收帧。" }}
      </p>
      <div v-else class="rv-frames__grid">
        <FrameCard
          v-for="frame in frames"
          :key="frame.id"
          :frame="frame"
          :url-for="urlFor"
          :marks="marks"
          @select="selected = $event"
        />
      </div>
    </section>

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
.rv-frames {
  display: grid;
  grid-template-columns: var(--px-240) var(--px-160) minmax(0, 1fr);
  gap: var(--app-space-md);
  align-items: start;
}

.rv-frames__defs {
  position: absolute;
  width: 0;
  height: 0;
  overflow: hidden;
}

.rv-frames__defs path {
  fill: var(--app-status-danger-text);
}

.rv-frames__rail {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-xs);
}

.rv-frames__phase {
  display: flex;
  align-items: center;
  gap: var(--app-space-xs);
  width: 100%;
  padding: var(--app-space-xs) var(--app-space-sm);
  border: var(--size-stroke-base) solid transparent;
  border-radius: var(--app-radius-sm);
  background: none;
  color: var(--app-text-primary);
  font-family: inherit;
  text-align: left;
  cursor: pointer;
}

.rv-frames__phase:hover {
  border-color: var(--app-border-strong);
  background: var(--app-bg-subtle);
}

.rv-frames__phase.is-on {
  border-color: var(--ink);
  background: var(--app-bg-subtle);
}

.rv-frames__phase-name {
  flex: 1 1 auto;
  min-width: 0;
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-snug);
  overflow-wrap: anywhere;
}

.rv-frames__phase-count {
  flex: none;
  color: var(--app-text-tertiary);
  font-family: var(--app-font);
  font-size: var(--app-size-14);
}

.rv-frames__roles {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-xs);
}

.rv-frames__label {
  margin: 0 0 var(--app-space-xs);
  color: var(--app-text-tertiary);
  font-size: var(--app-size-14);
}

.rv-frames__role {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--app-space-xs);
  padding: var(--app-space-xs) var(--app-space-sm);
  border: var(--size-stroke-base) solid var(--app-border-strong);
  border-radius: var(--app-radius-sm);
  background: var(--app-bg-card);
  color: var(--app-text-primary);
  font-family: inherit;
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  cursor: pointer;
}

.rv-frames__role.is-on {
  border-color: var(--ink);
  background: var(--app-bg-subtle);
}

.rv-frames__note {
  margin: var(--app-space-xs) 0 0;
  color: var(--app-text-tertiary);
  font-size: var(--app-size-14);
  line-height: var(--app-line-height-snug);
}

.rv-frames__body {
  min-width: 0;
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

.rv-frames__toggle {
  margin-left: auto;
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
  .rv-frames {
    grid-template-columns: minmax(0, 1fr);
  }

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
