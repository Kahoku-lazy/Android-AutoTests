<script setup lang="ts">
import { computed, reactive } from "vue"
import OrdinalMark from "@/shared/components/OrdinalMark.vue"
import { formatDuration } from "@/shared/helpers/duration"
import StepCard from "./StepCard.vue"
import type { ReportPhase, ReportStep } from "../types"

const props = defineProps<{
  phases: ReportPhase[]
  steps: ReportStep[]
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

function phaseMeta(phase: ReportPhase): string {
  const parts: string[] = []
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
      <div v-for="(block, bi) in phase.blocks" :key="bi" class="rv-role">
        <button
          v-if="block.label"
          type="button"
          class="rv-role__head"
          :aria-expanded="openRoles.has(`${pi}-${bi}`) ? 'true' : 'false'"
          @click="toggleRole(`${pi}-${bi}`)"
        >
          <span class="rv-caret" aria-hidden="true">{{
            openRoles.has(`${pi}-${bi}`) ? "▾" : "▸"
          }}</span>
          <span class="rv-role__label">{{ block.label }}</span>
          <span class="rv-role__agent">{{ block.agent }}</span>
        </button>

        <div v-if="!block.label || openRoles.has(`${pi}-${bi}`)" class="rv-role__body">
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
</template>
