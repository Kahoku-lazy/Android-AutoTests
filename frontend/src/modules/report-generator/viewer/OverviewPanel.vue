<script setup lang="ts">
import { computed } from "vue"
import { formatToken } from "@/shared/helpers/units"
import { stepStateText } from "../helpers/report-state"
import type { ReportCheck, ReportMetaPart } from "../types"

const props = defineProps<{ meta: ReportMetaPart | null }>()

const verdict = computed(() => (props.meta?.meta.ok === false ? "FAIL" : "PASS"))
const verdictDetail = computed(() => String(props.meta?.meta.verdict || ""))

function checkText(check: ReportCheck): string {
  return stepStateText(check.state, check.attempts)
}

function stateClass(check: ReportCheck): string {
  if (check.state === "passed") return "is-passed"
  if (check.state === "failed") return "is-failed"
  if (check.state === "running") return "is-running"
  return "is-unrun"
}
</script>

<template>
  <p class="rv-hint">这次运行的环境、输入条件、用量与产物。</p>
  <div class="rv-grid">
    <div class="rv-grid__row">
      <span>任务</span><b>{{ meta?.meta.task || "—" }}</b>
    </div>
    <div class="rv-grid__row">
      <span>结论</span>
      <b>
        {{ verdict }}
        <span v-if="verdictDetail" class="rv-grid__note">· {{ verdictDetail }}</span>
      </b>
    </div>
    <div class="rv-grid__row">
      <span>生成时间</span><b>{{ meta?.meta.generated_at || "—" }}</b>
    </div>
    <div class="rv-grid__row">
      <span>词元</span>
      <b>
        输入 {{ formatToken(Number(meta?.summary.tokens?.input ?? 0)) }} · 输出
        {{ formatToken(Number(meta?.summary.tokens?.output ?? 0)) }} · 缓存
        {{ formatToken(Number(meta?.summary.tokens?.cache_hit ?? 0)) }}
      </b>
    </div>
  </div>
  <div v-if="meta?.checks.length" class="rv-checks">
    <h4 class="rv-subtitle">验收事项</h4>
    <ol>
      <li v-for="(check, i) in meta.checks" :key="i">
        <b>
          {{ check.subject }}
          <span v-if="checkText(check)" class="rv-check__state" :class="stateClass(check)"
            >· {{ checkText(check) }}</span
          >
        </b>
        <span>{{ check.description }}</span>
        <span v-if="check.state === 'failed' && check.message" class="rv-check__note">
          驳回：{{ check.message }}
        </span>
      </li>
    </ol>
  </div>
  <div v-if="meta?.summary.by_tool.length" class="rv-checks">
    <h4 class="rv-subtitle">工具分布</h4>
    <ul class="rv-list">
      <li v-for="[tool, count] in meta.summary.by_tool" :key="tool">
        <span>{{ tool }}</span><b>{{ count }}</b>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.rv-grid {
  display: grid;
  gap: var(--app-space-xs);
}

.rv-grid__row {
  display: flex;
  justify-content: space-between;
  gap: var(--app-space-md);
  padding: var(--app-space-xs) 0;
  border-bottom: var(--size-stroke-hairline) solid var(--app-border-strong);
  font-size: var(--app-size-md);
}

.rv-grid__row span {
  color: var(--app-text-secondary);
}

.rv-grid__row b {
  font-family: var(--app-font);
  font-weight: var(--app-font-weight-regular);
  text-align: right;
  word-break: break-all;
}

.rv-grid__note {
  color: var(--app-text-secondary);
}

.rv-check__state {
  color: var(--app-text-secondary);
}

.rv-check__state.is-passed {
  color: var(--app-status-success-text);
}

.rv-check__state.is-failed {
  color: var(--app-status-danger-text);
}

.rv-check__state.is-running {
  color: var(--app-text-secondary);
}

.rv-check__note {
  display: block;
  margin-top: var(--app-space-xs);
  color: var(--app-text-secondary);
}

.rv-checks {
  margin-top: var(--app-space-md);
}

.rv-subtitle {
  margin: 0 0 var(--app-space-sm);
  font-size: var(--app-size-md);
  font-weight: var(--app-font-weight-regular);
}

.rv-checks ol {
  margin: 0;
  padding-left: var(--app-space-lg);
}

.rv-checks li {
  margin-bottom: var(--app-space-xs);
  font-size: var(--app-size-md);
}

.rv-checks li b {
  display: block;
}

.rv-checks li span {
  color: var(--app-text-secondary);
}

.rv-list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.rv-list li {
  display: flex;
  justify-content: space-between;
  gap: var(--app-space-md);
  padding: var(--app-space-xs) 0;
  border-bottom: var(--size-stroke-hairline) solid var(--app-border-strong);
  font-size: var(--app-size-md);
}

.rv-list li b {
  font-family: var(--app-font);
}
</style>
