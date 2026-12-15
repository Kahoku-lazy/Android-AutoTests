<script setup lang="ts">
import { computed, reactive } from "vue"
import OrdinalMark from "@/shared/components/OrdinalMark.vue"
import { formatDuration } from "@/shared/helpers/duration"
import { stepStateText } from "../helpers/report-state"
import StepCard from "./StepCard.vue"
import type { ReportBlock, ReportCheck, ReportPhase, ReportStep } from "../types"

interface AttemptGroup {
  attempt: number
  blocks: ReportBlock[]
}

interface PhaseView {
  groups: AttemptGroup[]
  showAttempts: boolean
  verdictNote: string
}

const props = defineProps<{
  phases: ReportPhase[]
  steps: ReportStep[]
  checks?: ReportCheck[]
  urlFor: (key: string) => string
}>()

const emit = defineEmits<{ zoom: [src: string] }>()

const openPhases = reactive(new Set<number>())
const openRoles = reactive(new Set<string>())

const stepMap = computed(() => new Map(props.steps.map((step) => [step.index, step])))

function togglePhase(index: number): void {
  if (openPhases.has(index)) openPhases.delete(index)
  else openPhases.add(index)
}

function toggleRole(key: string): void {
  if (openRoles.has(key)) openRoles.delete(key)
  else openRoles.add(key)
}

function phaseTime(value: number | undefined): string {
  const ms = Number(value ?? Number.NaN)
  if (!Number.isFinite(ms)) return ""
  const text = formatDuration(ms)
  return text === "0s" ? "" : text
}

const phaseViews = computed<PhaseView[]>(() =>
  props.phases.map((phase, index) => {
    const groups: AttemptGroup[] = []
    for (const block of phase.blocks) {
      const attempt = Number(block.attempt ?? 0)
      const last = groups[groups.length - 1]
      if (!last || last.attempt !== attempt) groups.push({ attempt, blocks: [block] })
      else last.blocks.push(block)
    }
    const statePosition = props.phases.slice(0, index + 1).filter((item) => item.state).length - 1
    const verdictNote =
      phase.state === "failed" ? (props.checks?.[statePosition]?.message ?? "") : ""
    return { groups, showAttempts: groups.length > 1, verdictNote }
  }),
)

function phaseMeta(phase: ReportPhase): string {
  const parts: string[] = []
  const verdict = stepStateText(phase.state, phase.attempt)
  if (verdict) parts.push(verdict)
  const model = phaseTime(phase.model_ms)
  const tool = phaseTime(phase.tool_ms)
  if (model) parts.push(`模型时间 ${model}`)
  if (tool) parts.push(`工具时间 ${tool}`)
  parts.push(`${phase.count} 次调用`, `${phase.roles} 个角色`)
  return parts.join(" · ")
}
</script>

<template>
  <p class="rv-hint">按子目标分组；点标题逐层展开（子目标 → 角色 → 工具卡），截图按需加载。</p>
  <div v-for="(phase, pi) in phases" :key="pi" class="rv-phase">
    <button
      type="button"
      class="rv-phase__head"
      :aria-expanded="openPhases.has(pi) ? 'true' : 'false'"
      @click="togglePhase(pi)"
    >
      <span class="rv-caret" aria-hidden="true">{{ openPhases.has(pi) ? "▾" : "▸" }}</span>
      <OrdinalMark :value="pi + 1" label="子目标" />
      <span class="rv-phase__name">{{ phase.name }}</span>
      <span class="rv-phase__meta">{{ phaseMeta(phase) }}</span>
    </button>

    <div v-if="openPhases.has(pi)" class="rv-phase__body">
      <p v-if="phaseViews[pi].verdictNote" class="rv-text rv-text--hint">
        {{ phaseViews[pi].verdictNote }}
      </p>
      <div v-for="(group, gi) in phaseViews[pi].groups" :key="gi" class="rv-attempt">
        <p v-if="phaseViews[pi].showAttempts" class="rv-attempt__head">第 {{ group.attempt }} 次</p>
        <div v-for="(block, bi) in group.blocks" :key="bi" class="rv-role">
          <button
            v-if="block.label"
            type="button"
            class="rv-role__head"
            :aria-expanded="openRoles.has(`${pi}-${gi}-${bi}`) ? 'true' : 'false'"
            @click="toggleRole(`${pi}-${gi}-${bi}`)"
          >
            <span class="rv-caret" aria-hidden="true">{{
              openRoles.has(`${pi}-${gi}-${bi}`) ? "▾" : "▸"
            }}</span>
            <span class="rv-role__label">{{ block.label }}</span>
            <span class="rv-role__agent">{{ block.agent }}</span>
          </button>

          <div v-if="!block.label || openRoles.has(`${pi}-${gi}-${bi}`)" class="rv-role__body">
            <template v-for="(item, ii) in block.items" :key="ii">
              <StepCard
                v-if="item.kind === 'tool' && stepMap.get(Number(item.step))"
                :step="stepMap.get(Number(item.step))!"
                :url-for="urlFor"
                @zoom="emit('zoom', $event)"
              />
              <p v-else-if="item.kind === 'text'" class="rv-text">{{ item.text }}</p>
              <p v-else-if="item.kind === 'thinking'" class="rv-text rv-text--think">
                {{ item.text }}
              </p>
              <p v-else-if="item.kind === 'hint'" class="rv-text rv-text--hint">
                {{ item.text }}
              </p>
              <p v-else class="rv-text rv-text--misc">{{ item.type || "未识别内容" }}</p>
            </template>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
