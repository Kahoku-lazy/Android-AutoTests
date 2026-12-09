<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from "vue"
import { useRoute, useRouter } from "vue-router"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import FilterTabs from "@/shared/components/FilterTabs.vue"
import OrdinalMark from "@/shared/components/OrdinalMark.vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import { fetchReportDocument } from "../api"
import StepCard from "./StepCard.vue"
import { useReportMedia } from "./useReportMedia"
import "./index.style.css"
import type {
  ReportEventsPart,
  ReportMetaPart,
  ReportRawPart,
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
const rawPart = ref<ReportRawPart | null>(null)
const view = ref("report")

const openPhases = reactive(new Set<number>())
const openRoles = reactive(new Set<string>())
const openCalls = reactive(new Set<number>())
const events = ref<Record<string, unknown>[]>([])
const eventCursor = ref("")
const eventsLoading = ref(false)
const eventsDone = ref(false)
const zoomSrc = ref("")
const media = useReportMedia(
  () => run.value,
  () => name.value,
)

const tabs = [
  { key: "report", label: "报告" },
  { key: "overview", label: "概览" },
  { key: "stage", label: "阶段" },
  { key: "events", label: "事件流" },
  { key: "raw", label: "原始记录" },
]
const tabItems = computed(() =>
  tabs.map((tab) => ({ ...tab, panelId: `rv-panel-${tab.key}` })),
)
const viewLabel = computed(
  () => tabs.find((tab) => tab.key === view.value)?.label || "报告详情",
)

const title = computed(() => meta.value?.meta.title || meta.value?.meta.task || "报告详情")
const subtitle = computed(() => `${run.value} / ${name.value}`)
const supported = computed(() => !meta.value || meta.value.schema === "agent-report/1")
const failed = computed(() => (meta.value?.meta.ok === false ? "是" : "否"))

const summaryCells = computed(() => {
  const data = meta.value
  if (!data) return []
  return [
    { label: "结论", value: data.meta.verdict || "—" },
    { label: "耗时", value: `${Number(data.summary.cost_s || 0).toFixed(2)}s` },
    { label: "工具", value: String(data.summary.tool_calls || 0) },
    { label: "失败", value: String(data.summary.failed || 0) },
    { label: "截图", value: String(data.summary.screenshots || 0) },
    { label: "Token", value: Number(data.summary.tokens?.total || 0).toLocaleString() },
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

async function ensureRaw() {
  if (rawPart.value) return
  const { data } = await fetchReportDocument<ReportRawPart>(run.value, name.value, "raw")
  if (data.data) rawPart.value = data.data
}

async function loadEvents(reset = false) {
  if (eventsLoading.value || eventsDone.value) return
  eventsLoading.value = true
  try {
    const { data } = await fetchReportDocument<ReportEventsPart>(run.value, name.value, "events", {
      cursor: reset ? "" : eventCursor.value,
      limit: "100",
    })
    const part = data.data
    if (!part) return
    events.value = reset ? part.items : [...events.value, ...part.items]
    eventCursor.value = part.cursor
    if (!part.cursor) eventsDone.value = true
  } finally {
    eventsLoading.value = false
  }
}

async function switchView(key: string) {
  view.value = key
  if (key === "report" || key === "stage") await ensureReport()
  if (key === "trace") await ensureTrace()
  if (key === "raw") await ensureRaw()
  if (key === "events" && !events.value.length) await loadEvents(true)
}

function togglePhase(index: number) {
  if (openPhases.has(index)) openPhases.delete(index)
  else openPhases.add(index)
}

function toggleRole(key: string) {
  if (openRoles.has(key)) openRoles.delete(key)
  else openRoles.add(key)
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

function fieldRows(row: Record<string, unknown>) {
  return Object.entries(row)
    .filter(([key]) => !["event", "type", "t_ms"].includes(key))
    .map(([key, value]) => {
      const text = typeof value === "string" ? value : JSON.stringify(value)
      return { key, text: text ?? "", long: (text ?? "").length > 120 }
    })
}

function eventLabel(row: Record<string, unknown>) {
  return String(row.event || row.type || "事件")
}

function eventTime(row: Record<string, unknown>) {
  const value = row.t_ms ?? row.recv_ms ?? row.at ?? ""
  return typeof value === "number" ? `${value} ms` : String(value ?? "")
}

onMounted(async () => {
  await loadMeta()
  if (!error.value) await switchView(view.value)
})
watch([run, name], async () => {
  reportPart.value = null
  tracePart.value = null
  rawPart.value = null
  events.value = []
  eventCursor.value = ""
  eventsDone.value = false
  await loadMeta()
  if (!error.value) await switchView(view.value)
})
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell report-workbench">
    <WorkbenchHeader :title="title" :subtitle="subtitle" icon="file-bar-chart">
      <template #actions>
        <DoodleBtn tone="paper" @click="backToList">返回报告列表</DoodleBtn>
      </template>
    </WorkbenchHeader>

    <div class="doc-body">
      <p class="rv-path">{{ subtitle }}</p>

      <div v-if="loading" class="rv-state">正在读取报告…</div>

      <ErrorState v-else-if="error" :message="error" @retry="loadMeta" />

      <div v-else-if="!supported" class="rv-state">
        报告版本不受支持（{{ meta?.schema }}），请升级平台后再打开。
      </div>

      <template v-else>
        <div class="rv-summary">
          <div
            v-for="cell in summaryCells"
            :key="cell.label"
            class="rv-cell"
            :class="{ 'is-danger': cell.label === '失败' && failed === '是' }"
          >
            <span class="rv-cell__label">{{ cell.label }}</span>
            <span class="rv-cell__value">{{ cell.value }}</span>
          </div>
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
          <p class="rv-hint">
            按子目标分组；点标题逐层展开（子目标 → 角色 → 工具卡），截图按需加载。
          </p>
          <div v-if="!reportPart" class="rv-state">正在读取报告正文…</div>
          <template v-else>
            <div v-for="(phase, pi) in reportPart.phases" :key="pi" class="rv-phase">
              <button
                type="button"
                class="rv-phase__head"
                :aria-expanded="openPhases.has(pi) ? 'true' : 'false'"
                @click="togglePhase(pi)"
              >
                <span class="rv-caret" aria-hidden="true">{{
                  openPhases.has(pi) ? "▾" : "▸"
                }}</span>
                <OrdinalMark :value="pi + 1" label="子目标" />
                <span class="rv-phase__name">{{ phase.name }}</span>
                <span class="rv-phase__meta">{{ phase.count }} 次调用</span>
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
                        :url-for="media.urlFor"
                        @zoom="zoomSrc = $event"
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
        </section>

        <section
          v-else-if="view === 'overview'"
          id="rv-panel-overview"
          role="tabpanel"
          :aria-label="viewLabel"
          class="rv-panel"
        >
          <p class="rv-hint">这次运行的环境、输入条件、用量与产物。</p>
          <div class="rv-grid">
            <div class="rv-grid__row">
              <span>任务</span><b>{{ meta?.meta.task || "—" }}</b>
            </div>
            <div class="rv-grid__row">
              <span>结论</span><b>{{ meta?.meta.verdict || "—" }}</b>
            </div>
            <div class="rv-grid__row">
              <span>生成时间</span><b>{{ meta?.meta.generated_at || "—" }}</b>
            </div>
            <div class="rv-grid__row">
              <span>Token</span>
              <b>
                输入 {{ meta?.summary.tokens?.input ?? 0 }} · 输出
                {{ meta?.summary.tokens?.output ?? 0 }} · 缓存
                {{ meta?.summary.tokens?.cache_hit ?? 0 }}
              </b>
            </div>
          </div>
          <div v-if="meta?.checks.length" class="rv-checks">
            <h4 class="rv-subtitle">验收事项</h4>
            <ol>
              <li v-for="(check, i) in meta.checks" :key="i">
                <b>{{ check.subject }}</b>
                <span>{{ check.description }}</span>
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
        </section>

        <section
          v-else-if="view === 'stage'"
          id="rv-panel-stage"
          role="tabpanel"
          :aria-label="viewLabel"
          class="rv-panel"
        >
          <p class="rv-hint">按子目标分组；展开看该分组下的调用与内容。</p>
          <div v-if="!reportPart" class="rv-state">正在读取阶段…</div>
          <ul v-else class="rv-list">
            <li v-for="(phase, pi) in reportPart.phases" :key="pi">
              <span>{{ pi + 1 }}. {{ phase.name }}</span>
              <b>{{ phase.count }} 次调用 · {{ phase.roles }} 个角色</b>
            </li>
          </ul>
        </section>

        <section
          v-else-if="view === 'trace'"
          role="tabpanel"
          aria-label="轨迹"
          class="rv-panel"
        >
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

        <section
          v-else-if="view === 'events'"
          id="rv-panel-events"
          role="tabpanel"
          :aria-label="viewLabel"
          class="rv-panel"
        >
          <p class="rv-hint">事件逐条列出；长字段折叠后展开看全文。</p>
          <div class="rv-events">
            <div v-for="(row, index) in events" :key="index" class="rv-event">
              <span class="rv-event__time">{{ eventTime(row) }}</span>
              <span class="rv-event__type">{{ eventLabel(row) }}</span>
              <div class="rv-event__fields">
                <template v-for="field in fieldRows(row)" :key="field.key">
                  <details v-if="field.long" class="rv-kv">
                    <summary>{{ field.key }}</summary>
                    <pre>{{ field.text }}</pre>
                  </details>
                  <span v-else class="rv-kv"
                    ><i>{{ field.key }}</i
                    >{{ field.text }}</span
                  >
                </template>
              </div>
            </div>
            <p v-if="!events.length && !eventsLoading" class="rv-state">本轮没有可展示的事件。</p>
          </div>
          <div class="rv-more">
            <DoodleBtn
              v-if="!eventsDone"
              tone="paper"
              :disabled="eventsLoading"
              @click="loadEvents(false)"
            >
              {{ eventsLoading ? "加载中…" : "加载更多" }}
            </DoodleBtn>
          </div>
        </section>

        <section
          v-else-if="view === 'raw'"
          id="rv-panel-raw"
          role="tabpanel"
          :aria-label="viewLabel"
          class="rv-panel"
        >
          <p class="rv-hint">记录原文的定位；需要全文时按文件名到运行目录取。</p>
          <div v-if="!rawPart" class="rv-state">正在读取定位…</div>
          <div v-else class="rv-grid">
            <div v-for="(value, key) in rawPart" :key="key" class="rv-grid__row">
              <span>{{ key }}</span><b>{{ value }}</b>
            </div>
          </div>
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
