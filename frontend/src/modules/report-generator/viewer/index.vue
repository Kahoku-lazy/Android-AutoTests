<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue"
import { useRoute, useRouter } from "vue-router"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import FilterTabs from "@/shared/components/FilterTabs.vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import KpiCard from "@/shared/components/KpiCard.vue"
import { formatToken } from "@/shared/helpers/units"
import { orchestrationLabel } from "@/shared/helpers/orchestration"
import { fetchReportDocument } from "../api"
import ReportTree from "./ReportTree.vue"
import ReportFrames from "./ReportFrames.vue"
import OverviewPanel from "./OverviewPanel.vue"
import { useReportMedia } from "./useReportMedia"
import "./index.style.css"
import type { ReportMetaPart, ReportReportPart } from "../types"

const route = useRoute()
const router = useRouter()

const run = computed(() => String(route.params.run || ""))
const name = computed(() => String(route.params.name || ""))
const loading = ref(false)
const error = ref("")
const meta = ref<ReportMetaPart | null>(null)
const reportPart = ref<ReportReportPart | null>(null)
const view = ref("overview")
const zoomSrc = ref("")
const media = useReportMedia(
  () => run.value,
  () => name.value,
)

const tabs = [
  { key: "overview", label: "概览" },
  { key: "shots", label: "截图" },
  { key: "report", label: "报告" },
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

const verdictLabel = computed(() => {
  const ok = meta.value?.meta.ok
  if (ok === true) return "PASS"
  if (ok === false) return "FAIL"
  return "—"
})
const verdictDetail = computed(() => String(meta.value?.meta.verdict || ""))

const stepFailed = computed(
  () => (meta.value?.checks || []).filter((check) => check.state === "failed").length,
)
const hasStepState = computed(() => (meta.value?.checks || []).some((check) => check.state))
const failedValue = computed(() => {
  const data = meta.value
  if (!data) return "0"
  return String(hasStepState.value ? stepFailed.value : data.summary.failed || 0)
})

const summaryCells = computed(() => {
  const data = meta.value
  if (!data) return []
  return [
    {
      label: "结论",
      value: verdictLabel.value,
      note: verdictDetail.value,
      color: data.meta.ok === false ? "var(--c-runner)" : "var(--c-device)",
      shape: "circle" as const,
    },
    {
      label: "耗时",
      value: `${Number(data.summary.cost_s || 0).toFixed(2)}s`,
      note: "",
      color: "var(--c-report)",
      shape: "diamond" as const,
    },
    {
      label: "工具",
      value: String(data.summary.tool_calls || 0),
      note: "",
      color: "var(--c-workflow)",
      shape: "square" as const,
    },
    {
      label: "失败",
      value: failedValue.value,
      note: "",
      color: "var(--c-runner)",
      shape: "triangle" as const,
    },
    {
      label: "截图",
      value: String(data.summary.screenshots || 0),
      note: "",
      color: "var(--c-case)",
      shape: "diamond" as const,
    },
    {
      label: "词元",
      value: formatToken(Number(data.summary.tokens?.total || 0)),
      note: "",
      color: "var(--c-ai)",
      shape: "square" as const,
    },
  ]
})

const totalCalls = computed(() => {
  const summary = meta.value?.summary.tool_calls
  if (typeof summary === "number") return summary
  return (reportPart.value?.phases || []).reduce((sum, phase) => sum + (phase.count || 0), 0)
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

async function switchView(key: string) {
  view.value = key
  if (key === "report" || key === "shots") await ensureReport()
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
          >
            <p v-if="cell.note" class="rv-kpi__note">{{ cell.note }}</p>
          </KpiCard>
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
          v-if="view === 'overview'"
          id="rv-panel-overview"
          role="tabpanel"
          :aria-label="viewLabel"
          class="rv-panel"
        >
          <OverviewPanel :meta="meta" />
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
          v-else-if="view === 'report'"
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
            :checks="meta?.checks || []"
            :url-for="media.urlFor"
            @zoom="zoomSrc = $event"
          />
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
