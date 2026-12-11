<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from "vue"
import { useRoute, useRouter } from "vue-router"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import FilterTabs from "@/shared/components/FilterTabs.vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import KpiCard from "@/shared/components/KpiCard.vue"
import { orchestrationLabel } from "@/shared/helpers/orchestration"
import { fetchReportDocument } from "../api"
import ReportTree from "./ReportTree.vue"
import ReportFrames from "./ReportFrames.vue"
import OverviewPanel from "./OverviewPanel.vue"
import { useReportMedia } from "./useReportMedia"
import "./index.style.css"
import type {
  ReportMetaPart,
  ReportReportPart,
  ReportSpan,
  ReportStep,
  ReportTracePart,
} from "../types"

const route = useRoute()
const router = useRouter()

const run = computed(() => String(route.params.run || ""))
const name = computed(() => String(route.params.name || ""))
const loading = ref(false)
const error = ref("")
const meta = ref<ReportMetaPart | null>(null)
const reportPart = ref<ReportReportPart | null>(null)
const tracePart = ref<ReportTracePart | null>(null)
const view = ref("report")
const openCalls = reactive(new Set<number>())
const zoomSrc = ref("")
const media = useReportMedia(
  () => run.value,
  () => name.value,
)

const tabs = [
  { key: "report", label: "报告" },
  { key: "shots", label: "截图" },
  { key: "overview", label: "概览" },
]
const tabItems = computed(() => tabs.map((tab) => ({ ...tab, panelId: `rv-panel-${tab.key}` })))
const viewLabel = computed(() => tabs.find((tab) => tab.key === view.value)?.label || "报告详情")

const title = computed(() => {
  const data = meta.value
  if (!data) return "报告详情"
  return (
    data.case?.case_label ||
    data.case?.task_title ||
    data.meta.title ||
    data.meta.task ||
    "报告详情"
  )
})
const orchestration = computed(() => meta.value?.case?.orchestration || "")
const subtitle = computed(() => `${run.value} / ${name.value}`)
const supported = computed(() => !meta.value || meta.value.schema === "agent-report/1")
const failed = computed(() => (meta.value?.meta.ok === false ? "是" : "否"))

const summaryCells = computed(() => {
  const data = meta.value
  if (!data) return []
  return [
    {
      label: "结论",
      value: data.meta.verdict || "—",
      color: data.meta.ok === false ? "var(--c-runner)" : "var(--c-device)",
      shape: "circle" as const,
    },
    {
      label: "耗时",
      value: `${Number(data.summary.cost_s || 0).toFixed(2)}s`,
      color: "var(--c-report)",
      shape: "diamond" as const,
    },
    {
      label: "工具",
      value: String(data.summary.tool_calls || 0),
      color: "var(--c-workflow)",
      shape: "square" as const,
    },
    {
      label: "失败",
      value: String(data.summary.failed || 0),
      color: "var(--c-runner)",
      shape: "triangle" as const,
    },
    {
      label: "截图",
      value: String(data.summary.screenshots || 0),
      color: "var(--c-case)",
      shape: "diamond" as const,
    },
    {
      label: "Token",
      value: Number(data.summary.tokens?.total || 0).toLocaleString(),
      color: "var(--c-ai)",
      shape: "square" as const,
    },
  ]
})

const steps = computed<ReportStep[]>(() => reportPart.value?.steps || tracePart.value?.steps || [])
const stepMap = computed(() => new Map(steps.value.map((step) => [step.index, step])))
const totalCalls = computed(() =>
  (reportPart.value?.phases || []).reduce((sum, phase) => sum + (phase.count || 0), 0),
)

const timeline = computed(() => {
  const spans = tracePart.value?.spans || []
  const total = spans.reduce((max, span) => Math.max(max, Number(span.end_ms) || 0), 0)
  if (!total) return null
  const bar = (span: ReportSpan) => {
    const start = Number(span.start_ms) || 0
    const end = Math.max(Number(span.end_ms) || 0, start)
    return {
      key: `${span.kind}-${span.name}-${span.round}-${start}`,
      left: `${Math.max(0, Math.min((start / total) * 100, 100))}%`,
      width: `${Math.max(((end - start) / total) * 100, 0.6)}%`,
      title: `${span.name} · 第 ${span.round} 轮 · ${Math.round((end - start) * 10) / 10} ms`,
      span,
    }
  }
  const ticks: { key: string; left: string; label: string }[] = []
  const stepMs = total <= 20000 ? 5000 : total <= 60000 ? 10000 : 15000
  for (let tick = 0; tick <= total; tick += stepMs) {
    ticks.push({
      key: `tick-${tick}`,
      left: `${Math.min((tick / total) * 100, 100)}%`,
      label: `${Math.floor(tick / 1000)}s`,
    })
  }
  return {
    rows: [
      { label: "模型", kind: "model", bars: spans.filter((s) => s.kind === "model").map(bar) },
      { label: "工具", kind: "tool", bars: spans.filter((s) => s.kind === "tool").map(bar) },
    ],
    ticks,
  }
})

async function loadMeta() {
  if (!run.value || !name.value) {
    error.value = "报告定位不完整"
    return
  }
  loading.value = true
  error.value = ""
  try {
    const { data } = await fetchReportDocument<ReportMetaPart>(run.value, name.value, "meta")
    if (!data.status || !data.data) throw new Error(data.message || "报告不存在")
    meta.value = data.data
  } catch (e) {
    meta.value = null
    error.value = errorMessage(e)
  } finally {
    loading.value = false
  }
}

async function ensureReport() {
  if (reportPart.value) return
  const { data } = await fetchReportDocument<ReportReportPart>(run.value, name.value, "report")
  if (data.data) reportPart.value = data.data
}

async function ensureTrace() {
  if (tracePart.value) return
  const { data } = await fetchReportDocument<ReportTracePart>(run.value, name.value, "trace")
  if (data.data) tracePart.value = data.data
}

async function switchView(key: string) {
  view.value = key
  if (key === "report" || key === "shots") await ensureReport()
  if (key === "trace") await ensureTrace()
}

function toggleCall(index: number) {
  if (openCalls.has(index)) openCalls.delete(index)
  else openCalls.add(index)
}

function backToList() {
  void router.push({ name: "report-generator" })
}

function errorMessage(value: unknown): string {
  if (value && typeof value === "object") {
    const response = (value as { response?: { data?: { message?: string } } }).response
    if (response?.data?.message) return response.data.message
    const message = (value as { message?: string }).message
    if (message) return message
  }
  return "报告不存在或无法读取"
}

onMounted(async () => {
  await loadMeta()
  if (!error.value) await switchView(view.value)
})
watch([run, name], async () => {
  reportPart.value = null
  tracePart.value = null
  await loadMeta()
  if (!error.value) await switchView(view.value)
})
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell report-workbench">
    <WorkbenchHeader :title="title" :subtitle="subtitle" icon="file-bar-chart">
      <template #title-extra>
        <ControlChip
          v-if="orchestration"
          variant="type"
          tone="info"
          :label="orchestrationLabel(orchestration)"
        />
      </template>
    </WorkbenchHeader>

    <div class="doc-body">
      <div class="rv-bar">
        <p class="rv-path">{{ subtitle }}</p>
        <DoodleBtn tone="paper" @click="backToList">返回报告列表</DoodleBtn>
      </div>

      <div v-if="loading" class="rv-state">正在读取报告…</div>

      <ErrorState v-else-if="error" :message="error" @retry="loadMeta" />

      <div v-else-if="!supported" class="rv-state">
        报告版本不受支持（{{ meta?.schema }}），请升级平台后再打开。
      </div>

      <template v-else>
        <div class="kpi-row">
          <KpiCard
            v-for="cell in summaryCells"
            :key="cell.label"
            :value="cell.value"
            :label="cell.label"
            :color="cell.color"
            :shape="cell.shape"
            skin="flat"
            :clickable="false"
          />
        </div>

        <FilterTabs
          :model-value="view"
          :tabs="tabItems"
          variant="solid"
          semantics="tabs"
          class="rv-tabs"
          @update:model-value="switchView"
        />

        <section
          v-if="view === 'report'"
          id="rv-panel-report"
          role="tabpanel"
          :aria-label="viewLabel"
          class="rv-panel"
        >
          <div v-if="!reportPart" class="rv-state">正在读取报告正文…</div>
          <ReportTree
            v-else
            :phases="reportPart.phases"
            :steps="reportPart.steps"
            :url-for="media.urlFor"
            @zoom="zoomSrc = $event"
          />
        </section>

        <section
          v-else-if="view === 'shots'"
          id="rv-panel-shots"
          role="tabpanel"
          :aria-label="viewLabel"
          class="rv-panel"
        >
          <div v-if="!reportPart" class="rv-state">正在读取报告正文…</div>
          <ReportFrames
            v-else
            :phases="reportPart.phases"
            :steps="reportPart.steps"
            :url-for="media.urlFor"
          />
        </section>

        <section
          v-else-if="view === 'overview'"
          id="rv-panel-overview"
          role="tabpanel"
          :aria-label="viewLabel"
          class="rv-panel"
        >
          <OverviewPanel :meta="meta" />
        </section>

        <section v-else-if="view === 'trace'" role="tabpanel" aria-label="轨迹" class="rv-panel">
          <p class="rv-hint">上为时间轴（模型 / 工具两条泳道）；下为调用列表，点行展开详情。</p>
          <div v-if="!tracePart" class="rv-state">正在读取轨迹…</div>
          <template v-else>
            <div v-if="timeline" class="rv-timeline">
              <div v-for="row in timeline.rows" :key="row.kind" class="rv-timeline__row">
                <span class="rv-timeline__label">{{ row.label }}</span>
                <div class="rv-timeline__track">
                  <AppTooltip v-for="bar in row.bars" :key="bar.key" :content="bar.title">
                    <span
                      class="rv-timeline__bar"
                      :class="`is-${row.kind}`"
                      :style="{ left: bar.left, width: bar.width }"
                    />
                  </AppTooltip>
                </div>
              </div>
              <div class="rv-timeline__axis">
                <span></span>
                <div class="rv-timeline__ticks">
                  <span
                    v-for="tick in timeline.ticks"
                    :key="tick.key"
                    class="rv-timeline__tick"
                    :style="{ left: tick.left }"
                    >{{ tick.label }}</span
                  >
                </div>
              </div>
            </div>
            <p v-else class="rv-state">本报告没有可展示的时间轴。</p>

            <div class="rv-calls">
              <div v-for="(span, si) in tracePart.spans" :key="si" class="rv-call">
                <button
                  type="button"
                  class="rv-call__head"
                  :aria-expanded="openCalls.has(si) ? 'true' : 'false'"
                  @click="toggleCall(si)"
                >
                  <ControlChip
                    variant="type"
                    :tone="span.kind === 'tool' ? 'info' : 'warning'"
                    :label="span.kind === 'tool' ? '工具' : '模型'"
                  />
                  <span class="rv-call__name">{{ span.name }}</span>
                  <span class="rv-call__meta"
                    >第 {{ span.round }} 轮 ·
                    {{ Math.round((span.end_ms - span.start_ms) * 10) / 10 }} ms</span
                  >
                </button>
                <div v-if="openCalls.has(si) && stepMap.get(span.step)" class="rv-call__body">
                  <div class="rv-code"><b>入参</b>{{ stepMap.get(span.step)!.input }}</div>
                  <div class="rv-code"><b>结果</b>{{ stepMap.get(span.step)!.output }}</div>
                </div>
              </div>
            </div>
          </template>
        </section>

        <p class="rv-foot">
          共 {{ totalCalls }} 次工具调用 · 事件 {{ meta?.events_digest.total ?? 0 }} 条
        </p>
      </template>
    </div>
    <div v-if="zoomSrc" class="rv-zoom" @click="zoomSrc = ''">
      <img class="rv-zoom__image" :src="zoomSrc" alt="放大截图" />
    </div>
  </div>
</template>
