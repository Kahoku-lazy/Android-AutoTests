<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from "vue"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import FilterTabs from "@/shared/components/FilterTabs.vue"
import OrdinalMark from "@/shared/components/OrdinalMark.vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import { renderMarkdown } from "@/shared/helpers/markdown"
import { fetchReportDocument } from "../api"
import StepCard from "./StepCard.vue"
import TracePanel from "./TracePanel.vue"
import { useReportMedia } from "./useReportMedia"
import "./index.style.css"
import type {
  ReportEventsPart,
  ReportMetaPart,
  ReportPhase,
  ReportRawPart,
  ReportReportPart,
  ReportSpan,
  ReportStep,
  ReportTracePart,
} from "../types"

const props = defineProps<{ run: string; name: string }>()

const emit = defineEmits<{ close: [] }>()

const run = computed(() => props.run)
const name = computed(() => props.name)
const loading = ref(false)
const error = ref("")
const meta = ref<ReportMetaPart | null>(null)
const reportPart = ref<ReportReportPart | null>(null)
const tracePart = ref<ReportTracePart | null>(null)
const rawPart = ref<ReportRawPart | null>(null)
const view = ref("report")

const openPhases = reactive(new Set<string>())
const openRoles = reactive(new Set<string>())
const drawer = reactive({
  open: false,
  span: null as ReportSpan | null,
  step: null as ReportStep | null,
  tab: "overview",
})
const events = ref<Record<string, unknown>[]>([])
const eventCursor = ref("")
const eventsLoading = ref(false)
const eventsDone = ref(false)
const zoomSrc = ref("")
const query = ref("")
const eventKind = ref("all")
const toast = ref("")
const cardMode = ref<"open" | "closed" | "none">("none")
const cardTick = ref(0)
let toastTimer: ReturnType<typeof setTimeout> | null = null
const media = useReportMedia(
  () => run.value,
  () => name.value,
)

const tabs = [
  { key: "report", label: "报告" },
  { key: "overview", label: "概览" },
  { key: "trace", label: "轨迹" },
  { key: "stage", label: "阶段" },
  { key: "events", label: "事件流" },
  { key: "raw", label: "原始记录" },
]

const drawerTabs = [
  { key: "overview", label: "概述" },
  { key: "input", label: "参数" },
  { key: "output", label: "结果" },
]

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
const totalShots = computed(() => (meta.value?.summary.screenshots ?? 0) as number)
const metaLine = computed(() => {
  const data = meta.value
  if (!data) return ""
  return [
    data.meta.source === "aligned" ? "SOP 运行" : "单角色运行",
    data.meta.generated_at,
    "执行者 + 验收者",
  ]
    .filter(Boolean)
    .join(" · ")
})

const visiblePhases = computed<ReportPhase[]>(() => {
  const phases = reportPart.value?.phases || []
  const needle = query.value.trim().toLowerCase()
  if (!needle) return phases
  return phases
    .map((phase) => ({
      ...phase,
      blocks: phase.blocks
        .map((block) => ({
          ...block,
          items: block.items.filter((item) => {
            if (item.kind === "tool") {
              const step = stepMap.value.get(Number(item.step))
              return step ? `${step.tool} ${step.note || ""}`.toLowerCase().includes(needle) : false
            }
            return String(item.text || "")
              .toLowerCase()
              .includes(needle)
          }),
        }))
        .filter((block) => block.items.length),
    }))
    .filter((phase) => phase.blocks.length)
})

const stageCards = computed(() =>
  (reportPart.value?.phases || []).map((phase, index) => {
    const check = meta.value?.checks?.[index]
    const tools = phase.blocks
      .flatMap((block) => block.items)
      .filter((item) => item.kind === "tool")
    const failedTools = tools.filter((item) => {
      const state = String(stepMap.value.get(Number(item.step))?.state || "").toLowerCase()
      return state !== "" && state !== "success" && state !== "ok"
    })
    return {
      index: index + 1,
      title: phase.name,
      calls: phase.count,
      verdict: failedTools.length ? "未通过" : "通过",
      detail:
        check?.description ||
        (failedTools.length ? `${failedTools.length} 个工具调用失败` : "该子目标的调用均成功"),
    }
  }),
)

const visibleEvents = computed(() => {
  if (eventKind.value === "all") return events.value
  return events.value.filter((row) => eventKindOf(row) === eventKind.value)
})

function eventKindOf(row: Record<string, unknown>): string {
  const label = String(row.event || row.type || "")
  if (label.includes("ModelCall")) return "model"
  if (label.includes("ToolCall")) return "tool"
  if (label.includes("ToolResult")) return "result"
  return "other"
}

function notify(text: string) {
  toast.value = text
  if (toastTimer) clearTimeout(toastTimer)
  toastTimer = setTimeout(() => (toast.value = ""), 1600)
}

async function copyText(value: string) {
  try {
    await navigator.clipboard.writeText(value)
    notify("已复制路径")
  } catch {
    notify("复制失败，请手动选择")
  }
}

function expandAll() {
  const phases = reportPart.value?.phases || []
  phases.forEach((phase) => {
    openPhases.add(phase.name)
    phase.blocks.forEach((block, bi) => {
      if (block.label) openRoles.add(`${phase.name}-${bi}`)
    })
  })
  cardMode.value = "open"
  cardTick.value += 1
}

function collapseAll() {
  openPhases.clear()
  openRoles.clear()
  cardMode.value = "closed"
  cardTick.value += 1
}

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

function togglePhase(key: string) {
  if (openPhases.has(key)) openPhases.delete(key)
  else openPhases.add(key)
}

function toggleRole(key: string) {
  if (openRoles.has(key)) openRoles.delete(key)
  else openRoles.add(key)
}

function openDrawer(span: ReportSpan) {
  drawer.open = true
  drawer.span = span
  drawer.step = stepMap.value.get(span.step) || null
  drawer.tab = "overview"
}

function closeDrawer() {
  drawer.open = false
  drawer.span = null
  drawer.step = null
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
  <Teleport to="body">
    <div class="rv-overlay report-workbench">
      <div class="doc-page doc-page--fixed wb-shell report-workbench">
        <WorkbenchHeader :title="title" :subtitle="subtitle" icon="file-bar-chart">
          <template #actions>
            <DoodleBtn tone="paper" @click="emit('close')">关闭</DoodleBtn>
          </template>
        </WorkbenchHeader>

        <div class="doc-body">
          <p class="rv-path">{{ subtitle }}</p>
          <p v-if="metaLine" class="rv-meta">{{ metaLine }}</p>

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

            <div class="rv-tabsbar">
              <FilterTabs
                :model-value="view"
                :tabs="tabs"
                class="rv-tabs"
                @update:model-value="switchView"
              />
              <span class="rv-tabsbar__spacer"></span>
              <DoodleBtn tone="paper" @click="expandAll">展开全部</DoodleBtn>
              <DoodleBtn tone="paper" @click="collapseAll">收起全部</DoodleBtn>
            </div>

            <section v-if="view === 'report'" class="rv-panel">
              <div class="rv-toolbar">
                <span class="rv-toolbar__count">
                  {{ reportPart?.phases.length ?? 0 }} 个子目标 · {{ totalCalls }} 次调用 ·
                  {{ totalShots }} 张截图
                </span>
                <input
                  v-model="query"
                  class="rv-search"
                  type="search"
                  placeholder="搜索工具名或意图"
                />
              </div>
              <p class="rv-hint">
                按子目标分组；点标题逐层展开（子目标 → 角色 → 工具卡），截图按需加载。
              </p>
              <div v-if="!reportPart" class="rv-state">正在读取报告正文…</div>
              <div v-else-if="!visiblePhases.length" class="rv-state">没有匹配的内容。</div>
              <template v-else>
                <div v-for="(phase, pi) in visiblePhases" :key="pi" class="rv-phase">
                  <button
                    type="button"
                    class="rv-phase__head"
                    :aria-expanded="openPhases.has(phase.name) ? 'true' : 'false'"
                    @click="togglePhase(phase.name)"
                  >
                    <span class="rv-caret" aria-hidden="true">{{
                      openPhases.has(phase.name) ? "▾" : "▸"
                    }}</span>
                    <OrdinalMark :value="pi + 1" label="子目标" />
                    <span class="rv-phase__name">{{ phase.name }}</span>
                    <span class="rv-phase__meta">{{ phase.count }} 次调用</span>
                  </button>

                  <div v-if="openPhases.has(phase.name)" class="rv-phase__body">
                    <div v-for="(block, bi) in phase.blocks" :key="bi" class="rv-role">
                      <button
                        v-if="block.label"
                        type="button"
                        class="rv-role__head"
                        :aria-expanded="openRoles.has(`${phase.name}-${bi}`) ? 'true' : 'false'"
                        @click="toggleRole(`${phase.name}-${bi}`)"
                      >
                        <span class="rv-caret" aria-hidden="true">{{
                          openRoles.has(`${phase.name}-${bi}`) ? "▾" : "▸"
                        }}</span>
                        <span class="rv-role__label">{{ block.label }}</span>
                        <span class="rv-role__agent">{{ block.agent }}</span>
                      </button>

                      <div
                        v-if="!block.label || openRoles.has(`${phase.name}-${bi}`)"
                        class="rv-role__body"
                      >
                        <template v-for="(item, ii) in block.items" :key="ii">
                          <StepCard
                            v-if="item.kind === 'tool' && stepMap.get(Number(item.step))"
                            :step="stepMap.get(Number(item.step))!"
                            :url-for="media.urlFor"
                            :mode="cardMode"
                            :tick="cardTick"
                            @zoom="zoomSrc = $event"
                          />
                          <div
                            v-else-if="item.kind === 'text'"
                            class="rv-text"
                            v-html="renderMarkdown(item.text || '')"
                          ></div>
                          <div
                            v-else-if="item.kind === 'thinking'"
                            class="rv-text rv-text--think"
                            v-html="renderMarkdown(item.text || '')"
                          ></div>
                          <div
                            v-else-if="item.kind === 'hint'"
                            class="rv-text rv-text--hint"
                            v-html="renderMarkdown(item.text || '')"
                          ></div>
                          <p v-else class="rv-text rv-text--misc">
                            {{ item.type || "未识别内容" }}
                          </p>
                        </template>
                      </div>
                    </div>
                  </div>
                </div>
              </template>
            </section>

            <section v-else-if="view === 'overview'" class="rv-panel">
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
                <div class="rv-grid__row">
                  <span>产物</span>
                  <b>
                    report.json · 事件 {{ meta?.events_digest.total ?? 0 }} 条 · 截图
                    {{ totalShots }} 张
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

            <section v-else-if="view === 'trace'" class="rv-panel">
              <p class="rv-hint">
                时间轴按模型 / 工具两条泳道；点条形或调用行查看该次调用的概述、参数与结果。
              </p>
              <div v-if="!tracePart" class="rv-state">正在读取轨迹…</div>
              <TracePanel v-else :part="tracePart" :steps="steps" @open="openDrawer" />
            </section>

            <section v-else-if="view === 'stage'" class="rv-panel">
              <p class="rv-hint">按 SOP 步骤给出结论与说明；展开细节请回到「报告」页签。</p>
              <div v-if="!reportPart" class="rv-state">正在读取阶段…</div>
              <div v-else class="rv-stage">
                <article v-for="card in stageCards" :key="card.index" class="rv-stage__card">
                  <div class="rv-stage__head">
                    <span class="rv-stage__no">{{ String(card.index).padStart(2, "0") }}</span>
                    <span class="rv-stage__title">{{ card.title }}</span>
                    <span
                      class="rv-verdict"
                      :class="card.verdict === '通过' ? 'is-pass' : 'is-fail'"
                      >{{ card.verdict }}</span
                    >
                    <span class="rv-stage__meta">{{ card.calls }} 次调用</span>
                  </div>
                  <p class="rv-stage__body">{{ card.detail }}</p>
                </article>
              </div>
            </section>

            <section v-else-if="view === 'events'" class="rv-panel">
              <p class="rv-hint">事件逐条列出；长字段折叠后展开看全文。</p>
              <div class="rv-chips">
                <button
                  v-for="item in [
                    { key: 'all', label: '全部' },
                    { key: 'model', label: '模型' },
                    { key: 'tool', label: '工具' },
                    { key: 'result', label: '结果' },
                  ]"
                  :key="item.key"
                  type="button"
                  class="rv-chip"
                  :class="{ 'is-active': eventKind === item.key }"
                  @click="eventKind = item.key"
                >
                  {{ item.label }}
                </button>
              </div>
              <div class="rv-events">
                <div v-for="(row, index) in visibleEvents" :key="index" class="rv-event">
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
                <p v-if="!visibleEvents.length && !eventsLoading" class="rv-state">
                  本轮没有可展示的事件。
                </p>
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

            <section v-else-if="view === 'raw'" class="rv-panel">
              <p class="rv-hint">记录原文：文件定位与各段 JSON，可展开查看。</p>
              <div v-if="!rawPart" class="rv-state">正在读取记录…</div>
              <template v-else>
                <div class="rv-grid">
                  <div v-for="(value, key) in rawPart.files" :key="key" class="rv-grid__row">
                    <span>{{ key }}</span>
                    <b>
                      {{ value }}
                      <button type="button" class="rv-copy" @click="copyText(value)">
                        复制路径
                      </button>
                    </b>
                  </div>
                </div>
                <details v-for="section in rawPart.sections" :key="section.key" class="rv-raw">
                  <summary>
                    {{ section.key }} · {{ section.chars.toLocaleString() }} 字{{
                      section.truncated ? "（已截断）" : ""
                    }}
                  </summary>
                  <pre>{{ section.text }}</pre>
                </details>
              </template>
            </section>

            <p class="rv-foot">
              共 {{ totalCalls }} 次工具调用 · 事件 {{ meta?.events_digest.total ?? 0 }} 条
            </p>
          </template>
        </div>
      </div>

      <div v-if="drawer.open" class="rv-drawer" @click.self="closeDrawer">
        <aside class="rv-drawer__panel">
          <div class="rv-drawer__head">
            <b class="rv-drawer__name">{{ drawer.span?.name }}</b>
            <span class="rv-drawer__meta">
              {{ drawer.span?.kind === "tool" ? "工具" : "模型" }} · 第 {{ drawer.span?.round }} 轮
            </span>
            <button type="button" class="rv-drawer__close" aria-label="关闭" @click="closeDrawer">
              ×
            </button>
          </div>
          <div class="rv-drawer__tabs">
            <button
              v-for="tab in drawerTabs"
              :key="tab.key"
              type="button"
              class="rv-drawer__tab"
              :class="{ active: drawer.tab === tab.key }"
              @click="drawer.tab = tab.key"
            >
              {{ tab.label }}
            </button>
          </div>
          <div class="rv-drawer__body">
            <div v-if="drawer.tab === 'overview'" class="rv-grid">
              <div class="rv-grid__row">
                <span>阶段</span><b>{{ drawer.step?.phase || "—" }}</b>
              </div>
              <div class="rv-grid__row">
                <span>轮次</span><b>第 {{ drawer.span?.round }} 轮</b>
              </div>
              <div class="rv-grid__row">
                <span>耗时</span>
                <b
                  >{{
                    Math.round(((drawer.span?.end_ms || 0) - (drawer.span?.start_ms || 0)) * 10) /
                    10
                  }}
                  ms</b
                >
              </div>
              <div class="rv-grid__row">
                <span>状态</span><b>{{ drawer.step?.state || "—" }}</b>
              </div>
              <div class="rv-grid__row">
                <span>意图</span><b>{{ drawer.step?.note || "（无）" }}</b>
              </div>
            </div>
            <pre v-else-if="drawer.tab === 'input'" class="rv-drawer__pre">{{
              drawer.step?.input || "（无参数）"
            }}</pre>
            <pre v-else class="rv-drawer__pre">{{ drawer.step?.output || "（无输出）" }}</pre>
          </div>
        </aside>
      </div>

      <div v-if="zoomSrc" class="rv-zoom" @click="zoomSrc = ''">
        <img class="rv-zoom__image" :src="zoomSrc" alt="放大截图" />
      </div>

      <div v-if="toast" class="rv-toast">{{ toast }}</div>
    </div>
  </Teleport>
</template>
