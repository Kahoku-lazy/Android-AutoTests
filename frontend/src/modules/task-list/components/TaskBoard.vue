<script setup lang="ts">
import { computed, ref } from "vue"
import { useRouter } from "vue-router"
import { ElMessage } from "element-plus"
import AppTable from "@/shared/components/AppTable.vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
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
  taskStatusLabel,
  workflowKindLabel,
  taskStatusTone,
} from "../constants"
import { caseHover } from "../helpers/case-identity"
import {
  creatorPenVars,
  formatTaskCost,
  formatTaskCreator,
  formatTaskDuration,
} from "../helpers/task-card"
import { fetchTaskReport } from "../api/tasks"
import { useTaskList } from "../composables/useTaskList"
import TaskCreateDialog from "./TaskCreateDialog.vue"
import FormDialog from "@/shared/components/patterns/FormDialog.vue"
import TaskStatsStrip from "./TaskStatsStrip.vue"
import { reportRoute, reportViewKind } from "@/shared/helpers/report-view"
import type { TaskRecord } from "@/shared/types/ai"

const router = useRouter()

const STATUS_OPTIONS = ["pending", "running", "success", "failed", "interrupted", "cancelled"]
const COLUMNS = [
  { dataIndex: "id", title: "编号", icon: "#", minWidth: 80, align: "center" },
  { dataIndex: "workflow_name", title: "工作流", icon: "☰", minWidth: 180, align: "left" },
  { dataIndex: "orchestration", title: "编排", icon: "☰", minWidth: 90, align: "center" },
  { dataIndex: "kind", title: "种类", icon: "☰", minWidth: 110, align: "center" },
  { dataIndex: "case_label", title: "用例", icon: "☰", minWidth: 180, align: "left" },
  { dataIndex: "status", title: "执行状态", icon: "●", minWidth: 120, align: "center" },
  { dataIndex: "device", title: "设备", icon: "▣", minWidth: 150, align: "center" },
  { dataIndex: "attachment", title: "附件", icon: "▤", minWidth: 160, align: "left" },
  { dataIndex: "created_by_name", title: "创建人", icon: "☺", minWidth: 110, align: "center" },
  { dataIndex: "created_at", title: "创建", icon: "◷", minWidth: 160, align: "center" },
  { dataIndex: "duration", title: "耗时", icon: "⏱", minWidth: 100, align: "center" },
  { dataIndex: "cost", title: "平台费用", icon: "¥", minWidth: 100, align: "right" },
  { dataIndex: "actions", title: "操作", icon: "✎", minWidth: 180, align: "center" },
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
    const url = URL.createObjectURL(new Blob([content], { type: "text/html" }))
    window.open(url, "_blank", "noopener")
    window.setTimeout(() => URL.revokeObjectURL(url), 60_000)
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
      <button type="button" class="control-key control-key--primary" @click="createOpen = true">
        新建任务
      </button>
      <div class="control-select task-workflow-filter">
        <el-select v-model="workflowId" placeholder="工作流">
          <el-option
            v-for="tab in workflowTabs"
            :key="tab.key"
            :label="tab.label"
            :value="tab.key"
          />
        </el-select>
      </div>
      <div class="control-select task-status-filter">
        <el-select v-model="statusFilter" clearable placeholder="执行状态">
          <el-option
            v-for="key in STATUS_OPTIONS"
            :key="key"
            :label="TASK_STATUS_LABELS[key]"
            :value="key"
          />
        </el-select>
      </div>
      <ConfirmButton
        severity="danger"
        type="danger"
        plain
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
      <span class="page-info"
        >第 {{ currentPage }} / {{ totalPages }} 页 · 共 {{ visibleTasks.length }} 条</span
      >
      <div class="page-nav">
        <AppTooltip content="上一页">
          <button
            type="button"
            class="control-key control-key--lg"
            aria-label="上一页"
            :disabled="currentPage <= 1"
            @click="goPage(currentPage - 1)"
          >
            <svg
              class="control-key__icon"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.5"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path d="M15 5 8 12l7 7" />
            </svg>
          </button>
        </AppTooltip>
        <AppTooltip content="下一页">
          <button
            type="button"
            class="control-key control-key--lg"
            aria-label="下一页"
            :disabled="currentPage >= totalPages"
            @click="goPage(currentPage + 1)"
          >
            <svg
              class="control-key__icon"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.5"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path d="M9 5l7 7-7 7" />
            </svg>
          </button>
        </AppTooltip>
      </div>
    </div>

    <AppTable
      class="task-table"
      :columns="COLUMNS"
      :data-source="pagedItems"
      row-key="id"
      :striped="true"
      :loading="loading"
      table-layout="fixed"
      accent="var(--c-ai)"
      empty-text="暂无数据"
    >
      <template v-for="col in COLUMNS" :key="col.dataIndex" v-slot:[`header-${col.dataIndex}`]>
        <span class="th-ico" aria-hidden="true">{{ col.icon }}</span>{{ col.title }}
      </template>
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
      <template #cell-orchestration="{ record }">{{
        orchestrationLabel(record.orchestration || "")
      }}</template>
      <template #cell-kind="{ record }">{{ workflowKindLabel(record.kind || "") }}</template>
      <template #cell-status="{ record }">
        <span class="status-pill" :class="`is-${taskStatusTone(record.status)}`">{{
          taskStatusLabel(record.status)
        }}</span>
      </template>
      <template #cell-device="{ record }">{{ deviceDisplay(record) }}</template>
      <template #cell-attachment="{ record }">{{ record.attachment_filename || "—" }}</template>
      <template #cell-created_by_name="{ record }">
        <AppTooltip v-if="record.created_by_name" :content="record.created_by_name">
          <span class="creator-tag" :style="creatorPenVars(record.created_by_name)">
            <i class="creator-tag__dot" aria-hidden="true" />
            <span class="creator-tag__name">{{ record.created_by_name }}</span>
          </span>
        </AppTooltip>
        <span v-else>{{ formatTaskCreator(record.created_by_name) }}</span>
      </template>
      <template #cell-duration="{ record }">{{
        formatTaskDuration(record.started_at, record.finished_at)
      }}</template>
      <template #cell-cost="{ record }">{{ formatTaskCost(record.deepseek_cost) }}</template>
      <template #cell-actions="{ record }">
        <button
          v-if="taskStatusTone(record.status) === 'running'"
          type="button"
          class="control-key control-key--danger"
          :disabled="cancellingId === record.id"
          @click="cancel(record)"
        >
          关闭
        </button>
        <button
          v-if="canRerun(record)"
          type="button"
          class="control-key control-key--primary"
          :disabled="rerunningId === record.id"
          @click="rerun(record)"
        >
          重新执行
        </button>
        <button
          v-if="record.report_run && record.report_name"
          type="button"
          class="control-key"
          @click="openReport(record)"
        >
          报告
        </button>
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

.task-toolbar,
.table-toolbar {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  flex-wrap: wrap;
}

.task-toolbar {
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

.task-workflow-filter {
  width: 200px;
}
.task-status-filter {
  width: 160px;
}
.page-nav {
  display: flex;
  gap: var(--app-space-sm);
  margin-left: auto;
}
.page-info {
  color: var(--app-text-secondary);
  font-size: var(--app-size-sm);
}
.th-ico {
  margin-right: 4px;
}
.status-pill {
  --sp-color: var(--app-border-strong);
  display: inline-flex;
  align-items: center;
  padding: 0 10px;
  border: 1.5px solid color-mix(in srgb, var(--sp-color) 75%, transparent);
  border-radius: var(--app-radius-pill);
  background: linear-gradient(
    180deg,
    color-mix(in srgb, var(--sp-color) 20%, var(--app-bg-card)),
    color-mix(in srgb, var(--sp-color) 5%, var(--app-bg-card))
  );
  color: var(--ink);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-bold);
  white-space: nowrap;
}

.status-pill.is-pending {
  --sp-color: var(--c-dashboard);
}
.status-pill.is-running {
  --sp-color: var(--c-workflow);
}
.status-pill.is-paused {
  --sp-color: var(--app-status-purple);
}
.status-pill.is-success {
  --sp-color: var(--app-status-success);
}
.status-pill.is-failed {
  --sp-color: var(--app-status-danger);
}
.status-pill.is-interrupted {
  --sp-color: var(--c-ops);
}
.status-pill.is-cancelled {
  --sp-color: var(--c-report);
}

.creator-tag {
  --cp-color: var(--app-border-strong);
  display: inline-flex;
  align-items: center;
  gap: var(--app-space-xs);
  max-width: 100%;
  padding: 0 var(--app-space-sm);
  border: 1.5px solid color-mix(in srgb, var(--cp-color) 70%, var(--ink));
  border-radius: var(--app-radius-sm);
  background: linear-gradient(
    135deg,
    color-mix(in srgb, var(--cp-color) 52%, var(--app-bg-card)) 0%,
    color-mix(in srgb, var(--cp-color) 12%, var(--app-bg-card)) 58%,
    color-mix(in srgb, var(--cp-color) 32%, var(--app-bg-card)) 100%
  );
  color: var(--ink);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-bold);
}

.creator-tag__dot {
  flex: none;
  width: 8px;
  height: 8px;
  border: 1px solid color-mix(in srgb, var(--ink) 55%, transparent);
  border-radius: 50%;
  background: var(--cp-color);
}

.creator-tag__name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
