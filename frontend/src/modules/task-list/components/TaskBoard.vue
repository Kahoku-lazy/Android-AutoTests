<script setup lang="ts">
import { computed, ref } from "vue"
import { useRouter } from "vue-router"
import { ElMessage } from "element-plus"
import AppTable from "@/shared/components/AppTable.vue"
import ControlPager from "@/shared/components/controls/ControlPager.vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import ControlSelect from "@/shared/components/controls/ControlSelect.vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import { truncateText } from "@/shared/helpers/text"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import ConfirmButton from "@/shared/components/patterns/ConfirmButton.vue"
import { usePagination } from "@/shared/composables/usePagination"
import {
  TASK_DEFAULT_PAGE_SIZE,
  TASK_PAGE_SIZE_OPTIONS,
  TASK_STATUS_LABELS,
  canRerunTask,
  orchestrationLabel,
  taskResultGlyph,
  taskResultVisual,
  taskStatusLabel,
  taskStatusTone,
} from "../constants"
import { caseHover } from "../helpers/case-identity"
import {
  formatTaskCost,
  formatTaskCreator,
  formatTaskDuration,
  taskCreatedDate,
  taskCreatedTime,
} from "../helpers/task-card"
import { fetchTaskReport } from "../api/tasks"
import { useTaskList } from "../composables/useTaskList"
import TaskCreateDialog from "./TaskCreateDialog.vue"
import FormDialog from "@/shared/components/patterns/FormDialog.vue"
import TaskStatsStrip from "./TaskStatsStrip.vue"
import { reportRoute, reportViewKind } from "@/shared/helpers/report-view"
import { openSandboxedReport } from "@/shared/helpers/report-html"
import type { TaskRecord } from "@/shared/types/ai"

const router = useRouter()

const STATUS_OPTIONS = ["pending", "running", "success", "failed", "interrupted", "cancelled"]
const COLUMNS = [
  { dataIndex: "id", title: "编号", minWidth: 80, align: "center" },
  { dataIndex: "workflow_name", title: "工作流", minWidth: 180, align: "left" },
  { dataIndex: "orchestration", title: "编排", minWidth: 96, align: "center" },
  { dataIndex: "case_label", title: "用例", minWidth: 180, align: "left" },
  { dataIndex: "status", title: "结果", minWidth: 96, align: "center" },
  { dataIndex: "device", title: "设备", minWidth: 150, align: "center" },
  { dataIndex: "created_by_name", title: "创建人", minWidth: 110, align: "center" },
  { dataIndex: "created_at", title: "创建", minWidth: 130, align: "center" },
  { dataIndex: "duration", title: "耗时", minWidth: 100, align: "center" },
  { dataIndex: "cost", title: "平台费用", minWidth: 110, align: "right" },
  { dataIndex: "actions", title: "操作", minWidth: 130, align: "center" },
]

const workflowId = ref("all")
const statusFilter = ref("")
const createOpen = ref(false)

interface TaskCreateHandle {
  run: () => Promise<void>
  close: () => void
  running: boolean
  canRun: boolean
}

const createRef = ref<TaskCreateHandle | null>(null)
const {
  tasks,
  workflows,
  stats,
  loading,
  error,
  load,
  rerunningId,
  cancellingId,
  filteredItems,
  emptyCopy,
  clearAll,
  rerun,
  cancel,
} = useTaskList()

const workflowTabs = computed(() => [
  { key: "all", label: "全部" },
  ...workflows.value.map((workflow) => ({ key: String(workflow.id), label: workflow.name })),
])

const workflowOptions = computed(() =>
  workflowTabs.value.map((tab) => ({ label: tab.label, value: tab.key })),
)

const statusOptions = computed(() =>
  STATUS_OPTIONS.map((key) => ({ label: TASK_STATUS_LABELS[key], value: key })),
)

const visibleTasks = computed(() =>
  filteredItems.value.filter((task) => {
    const workflowOk =
      workflowId.value === "all" || String(task.workflow_id || "") === workflowId.value
    const statusOk = !statusFilter.value || taskStatusTone(task.status) === statusFilter.value
    return workflowOk && statusOk
  }),
)

const { currentPage, totalPages, pagedItems, goPage } = usePagination(visibleTasks, {
  pageSize: TASK_DEFAULT_PAGE_SIZE,
  options: TASK_PAGE_SIZE_OPTIONS,
})

function deviceDisplay(task: TaskRecord): string {
  return (task.device_label || task.device_serial || "—").trim() || "—"
}

function canRerun(task: TaskRecord): boolean {
  return canRerunTask(task.status)
}

async function onCreated(): Promise<void> {
  await load()
}

async function openReport(task: TaskRecord) {
  if (!task.report_run || !task.report_name) return
  if (reportViewKind(task.report_name, task.view_kind) === "document") {
    await router.push(reportRoute(task.report_run, task.report_name))
    return
  }
  try {
    const content = await fetchTaskReport(task.report_run, task.report_name)
    if (!content) {
      ElMessage.error("报告不存在")
      return
    }
    openSandboxedReport(content)
  } catch {
    ElMessage.error("报告打开失败")
  }
}
</script>

<template>
  <section class="task-share">
    <TaskStatsStrip :stats="stats" :loading="loading" />
  </section>

  <section class="doc-section task-table-section">
    <div class="task-toolbar">
      <button type="button" class="control-key" @click="createOpen = true">新建任务</button>
      <ControlSelect
        v-model="workflowId"
        width="sm"
        :options="workflowOptions"
        placeholder="工作流"
      />
      <ControlSelect
        v-model="statusFilter"
        width="sm"
        clearable
        :options="statusOptions"
        placeholder="执行状态"
      />
      <ConfirmButton
        severity="danger"
        message="将删除全部任务记录，且不可恢复。确认清空？"
        title="调试 · 清空任务"
        confirm-text="清空"
        :disabled="!tasks.length"
        @confirm="clearAll"
        >调试 · 清空</ConfirmButton
      >
    </div>

    <ErrorState v-if="error && !loading" :message="error" @retry="load" />

    <div class="table-toolbar">
      <ControlPager
        class="control-pager--grow"
        :page="currentPage"
        :total-pages="totalPages"
        :count="visibleTasks.length"
        @change="goPage"
      />
    </div>

    <AppTable
      class="task-table"
      :columns="COLUMNS"
      :data-source="pagedItems"
      row-key="id"
      :loading="loading"
      table-layout="fixed"
      accent="var(--c-ai)"
      skin="flat"
      empty-text="暂无数据"
    >
      <template #cell-workflow_name="{ record }">
        <span class="workflow-cell">
          <span>{{ record.workflow_name || "—" }}</span>
          <span v-if="record.workflow_name" class="workflow-version">
            {{ record.release_version ? `v${record.release_version}` : "最新" }}
          </span>
        </span>
      </template>
      <template #cell-case_label="{ record }">
        <AppTooltip :content="caseHover(record.case_rows)">
          <span class="case-label">{{ record.case_label || "—" }}</span>
        </AppTooltip>
      </template>
      <template #cell-status="{ record }">
        <AppTooltip :content="taskStatusLabel(record.status)">
          <span
            class="task-result"
            :class="`is-${taskResultVisual(record.status)}`"
            role="img"
            :aria-label="taskStatusLabel(record.status)"
          >
            <span
              v-if="taskResultVisual(record.status) === 'spin'"
              class="task-result__spin"
              aria-hidden="true"
            ></span>
            <template v-else-if="taskResultGlyph(record.status)">{{
              taskResultGlyph(record.status)
            }}</template>
            <template v-else>{{ taskStatusLabel(record.status) }}</template>
          </span>
        </AppTooltip>
      </template>
      <template #cell-orchestration="{ record }">
        <AppTooltip v-if="record.orchestration" :content="String(record.orchestration)">
          <ControlChip
            variant="type"
            tone="neutral"
            :label="orchestrationLabel(record.orchestration)"
          />
        </AppTooltip>
        <span v-else>—</span>
      </template>
      <template #cell-device="{ record }">{{ deviceDisplay(record) }}</template>
      <template #cell-created_at="{ record }">
        <span class="task-stamp">
          <span>{{ taskCreatedDate(record.created_at) }}</span>
          <span class="task-stamp__time">{{ taskCreatedTime(record.created_at) }}</span>
        </span>
      </template>
      <template #cell-created_by_name="{ record }">
        <AppTooltip v-if="record.created_by_name" :content="record.created_by_name">
          <ControlChip
            variant="type"
            tone="neutral"
            :label="truncateText(record.created_by_name, 14)"
          />
        </AppTooltip>
        <span v-else>{{ formatTaskCreator(record.created_by_name) }}</span>
      </template>
      <template #cell-duration="{ record }">{{
        formatTaskDuration(record.started_at, record.finished_at)
      }}</template>
      <template #cell-cost="{ record }">{{ formatTaskCost(record.deepseek_cost) }}</template>
      <template #cell-actions="{ record }">
        <div class="task-actions">
          <button
            v-if="taskStatusTone(record.status) === 'running'"
            type="button"
            class="control-key control-key--danger"
            :disabled="cancellingId === record.id"
            @click="cancel(record)"
          >
            关闭
          </button>
          <AppTooltip v-if="canRerun(record)" content="重新执行">
            <button
              type="button"
              class="control-key control-key--icon control-key--primary"
              aria-label="重新执行"
              :disabled="rerunningId === record.id"
              @click="rerun(record)"
            >
              <svg
                class="control-key__icon"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8" />
                <path d="M21 3v5h-5" />
                <path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16" />
                <path d="M8 16H3v5" />
              </svg>
            </button>
          </AppTooltip>
          <AppTooltip v-if="record.report_run && record.report_name" content="报告">
            <button
              type="button"
              class="control-key control-key--icon control-key--success"
              aria-label="报告"
              @click="openReport(record)"
            >
              <svg
                class="control-key__icon"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z" />
                <path d="M14 2v4a2 2 0 0 0 2 2h4" />
                <path d="M16 13H8" />
                <path d="M16 17H8" />
                <path d="M10 9H8" />
              </svg>
            </button>
          </AppTooltip>
        </div>
      </template>
      <template #empty>
        <EmptyState icon="☰" :text="emptyCopy.text" :hint="emptyCopy.hint" />
      </template>
    </AppTable>
  </section>

  <FormDialog
    v-model="createOpen"
    title="新建任务"
    size="wide"
    submit-text="开始运行"
    :submitting="createRef?.running"
    :submit-disabled="!createRef?.canRun"
    @submit="createRef?.run()"
    @cancel="createOpen = false"
  >
    <TaskCreateDialog
      v-if="createOpen"
      ref="createRef"
      @close="createOpen = false"
      @submitted="onCreated"
    />
  </FormDialog>
</template>

<style scoped>
.case-label {
  display: inline-block;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.task-toolbar {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  flex-wrap: wrap;
  margin-bottom: var(--app-space-md);
}
.table-toolbar {
  margin-top: var(--app-space-sm);
  margin-bottom: var(--app-space-md);
}
.workflow-cell {
  display: inline-flex;
  align-items: baseline;
  gap: var(--app-space-xs);
  min-width: 0;
}

.workflow-version {
  flex: none;
  color: var(--app-text-tertiary);
  font-size: var(--app-size-xs);
}

.task-actions {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--app-space-sm);
}

.task-stamp {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  gap: var(--app-space-2);
  line-height: var(--app-line-height-tight);
  white-space: nowrap;
}

.task-stamp__time {
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
}

.task-result {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: var(--px-20);
  font-size: var(--app-size-md);
  line-height: var(--app-line-height-tight);
}

.task-result.is-text {
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
  white-space: nowrap;
}

.task-result__spin {
  display: inline-block;
  inline-size: var(--px-18);
  block-size: var(--px-18);
  border-style: solid;
  border-width: var(--size-stroke-base);
  border-color: var(--app-border-lighter);
  border-top-color: var(--comp-control-primary-line);
  border-radius: 50%;
  animation: task-result-spin 1.4s linear infinite;
}

@keyframes task-result-spin {
  to {
    transform: rotate(360deg);
  }
}

@media (prefers-reduced-motion: reduce) {
  .task-result__spin {
    animation: none;
  }
}
</style>
