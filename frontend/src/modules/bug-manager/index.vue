<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { ElMessage } from "element-plus"
import { useRouter } from "vue-router"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import ControlPager from "@/shared/components/controls/ControlPager.vue"
import ControlSeg from "@/shared/components/controls/ControlSeg.vue"
import ControlSearch from "@/shared/components/controls/ControlSearch.vue"
import ControlSelect from "@/shared/components/controls/ControlSelect.vue"
import KpiCard from "@/shared/components/KpiCard.vue"
import AppTable from "@/shared/components/AppTable.vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import ConfirmButton from "@/shared/components/patterns/ConfirmButton.vue"
import { confirmDecision } from "@/shared/components/patterns/confirm"
import BugDetailDrawer from "./components/BugDetailDrawer.vue"
import BugDistributionChart from "./components/BugDistributionChart.vue"
import BugIdentityCell from "./components/BugIdentityCell.vue"
import { batchUpdateBugStatus, getBug, updateBugStatus } from "./api"
import { openBugReport } from "./helpers/openBugReport"
import { useBugList } from "./composables/useBugList"
import {
  BUG_CATEGORY_OPTIONS,
  BUG_CLEAR,
  BUG_EMPTY_TEXT,
  BUG_KEYWORD_PLACEHOLDER,
  BUG_PAGE_HEADER,
  BUG_STATUS_OPTIONS,
  BUG_STATUS_PLACEHOLDER,
  BUG_SYNC,
  BUG_TABLE_COLUMNS,
  bugTaskLabel,
} from "./constants"
import type { BugStatus, BugTicket } from "./types"

type ChipTone = "neutral" | "success" | "warning" | "danger" | "info"

function statusTone(status: string): ChipTone {
  if (status === "open") return "danger"
  if (status === "resolved") return "success"
  return "neutral"
}

function categoryTone(category: string): ChipTone {
  if (category === "ui_automation") return "info"
  if (category === "requirement_breakdown") return "neutral"
  return "warning"
}

const {
  summary,
  distribution,
  owners,
  total,
  loading,
  syncing,
  error,
  category,
  status,
  keyword,
  PAGE_SIZE_OPTIONS,
  pageSize,
  currentPage,
  totalPages,
  pagedItems,
  setPageSize,
  goPage,
  load,
  sync,
  clearAll,
} = useBugList()
const pageSizeItems = computed(() =>
  PAGE_SIZE_OPTIONS.map((size) => ({ label: String(size), value: size })),
)

const columns = computed(() => [
  { type: "selection", width: 44, align: "center", reserveSelection: true },
  ...BUG_TABLE_COLUMNS,
])
const drawerOpen = ref(false)
const selected = ref<BugTicket | null>(null)
const detailLoading = ref(false)
const updating = ref(false)
const router = useRouter()
const tableRef = ref<InstanceType<typeof AppTable> | null>(null)
const selectedIds = ref<number[]>([])
const batching = ref(false)

const BATCH_ACTIONS: Record<BugStatus, string> = {
  resolved: "标记为已解决",
  ignored: "标记为已忽略",
  open: "重新打开",
}

const TASK_STATUS_TONE: Record<string, string> = {
  completed: "is-pass",
  failed: "is-fail",
}

function taskTone(status: string): string {
  return TASK_STATUS_TONE[status] || "is-muted"
}

function onSelectionChange(rows: BugTicket[]) {
  selectedIds.value = rows.map((row) => row.id)
}

function clearSelection() {
  tableRef.value?.tableRef?.clearSelection?.()
  selectedIds.value = []
}

watch([category, status, keyword], clearSelection)

async function batchStatus(next: BugStatus) {
  const ids = [...selectedIds.value]
  if (!ids.length || batching.value) return
  const ok = await confirmDecision({
    title: "请确认",
    message: `将已勾选的 ${ids.length} 条 BUG ${BATCH_ACTIONS[next]}？`,
    severity: "warning",
  })
  if (!ok) return
  batching.value = true
  try {
    const { data } = await batchUpdateBugStatus(ids, next)
    if (!data.status) throw new Error(data.message || "批量更新失败")
    await load()
    clearSelection()
    ElMessage.success(`已更新 ${data.data?.updated ?? 0} 条`)
  } catch (e) {
    ElMessage.error(errorMessage(e, "批量更新失败"))
  } finally {
    batching.value = false
  }
}

async function openTaskReport(row: BugTicket) {
  const result = await openBugReport(row, router)
  if (result === "running") ElMessage.info("任务进行中，报告未生成")
  else if (result === "missing") ElMessage.warning("报告不存在")
  else if (result === "error") ElMessage.error("报告打开失败")
}

async function clearAllBugs() {
  await clearAll()
  clearSelection()
}

async function openDetail(row: BugTicket, column?: { type?: string }, event?: Event) {
  const target = event?.target as HTMLElement | null
  if (column?.type === "selection" || target?.closest?.(".el-checkbox")) return
  selected.value = row
  drawerOpen.value = true
  detailLoading.value = true
  try {
    const { data } = await getBug(row.id)
    if (data.status && data.data) selected.value = data.data
    else ElMessage.error(data.message || "加载 BUG 详情失败")
  } catch (e) {
    ElMessage.error(errorMessage(e, "加载 BUG 详情失败"))
  } finally {
    detailLoading.value = false
  }
}

async function changeStatus(next: BugStatus) {
  if (!selected.value) return
  updating.value = true
  try {
    const { data } = await updateBugStatus(selected.value.id, next)
    if (!data.status || !data.data) throw new Error(data.message || "更新 BUG 状态失败")
    selected.value = data.data
    await load()
    ElMessage.success(`已更新为「${data.data.status_label}」`)
  } catch (e) {
    ElMessage.error(errorMessage(e, "更新 BUG 状态失败"))
  } finally {
    updating.value = false
  }
}

function errorMessage(error: unknown, fallback: string): string {
  if (error && typeof error === "object") {
    const response = (error as { response?: { data?: { message?: string } } }).response
    if (response?.data?.message) return response.data.message
    const message = (error as { message?: string }).message
    if (message) return message
  }
  return fallback
}
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell bug-workbench">
    <WorkbenchHeader
      :title="BUG_PAGE_HEADER.title"
      :subtitle="BUG_PAGE_HEADER.subtitle"
      :icon="BUG_PAGE_HEADER.icon"
      :icon-gradient="BUG_PAGE_HEADER.iconGradient"
    />

    <div class="doc-body">
      <section class="doc-section bug-stats">
        <div class="doc-section__header">
          <h3 class="doc-section__title">BUG 概览</h3>
        </div>
        <div class="kpi-row">
          <KpiCard
            :value="summary.total"
            label="全部 BUG"
            color="var(--c-report)"
            shape="diamond"
            skin="flat"
            :clickable="false"
          />
          <KpiCard
            :value="summary.ui_automation"
            label="UI 自动化"
            color="var(--c-ai)"
            shape="square"
            skin="flat"
            :clickable="false"
          />
          <KpiCard
            :value="summary.case_authoring"
            label="测试用例编写"
            color="var(--c-case)"
            shape="triangle"
            skin="flat"
            :clickable="false"
          />
          <KpiCard
            :value="summary.requirement_breakdown"
            label="需求拆解"
            color="var(--c-element)"
            shape="diamond"
            skin="flat"
            :clickable="false"
          />
          <KpiCard
            :value="summary.open"
            label="待处理"
            color="var(--c-runner)"
            shape="circle"
            skin="flat"
            :clickable="false"
          />
        </div>
      </section>

      <section class="doc-section bug-distribution">
        <div class="bug-distribution__heads">
          <h3 class="doc-section__title">BUG 分布</h3>
          <h3 class="doc-section__title bug-distribution__head">任务分类</h3>
          <h3 class="doc-section__title bug-distribution__head">BUG 归属</h3>
        </div>
        <BugDistributionChart :distribution="distribution" :owners="owners" />
      </section>

      <section class="doc-section bug-table-section">
        <div class="filter-bar">
          <ControlSelect v-model="category" :options="BUG_CATEGORY_OPTIONS" width="sm" />
          <ControlSearch v-model="keyword" width="sm" :placeholder="BUG_KEYWORD_PLACEHOLDER" />
          <ControlSelect
            v-model="status"
            width="sm"
            clearable
            :options="BUG_STATUS_OPTIONS"
            :placeholder="BUG_STATUS_PLACEHOLDER"
          />
          <button type="button" class="control-key" :disabled="syncing" @click="sync">
            {{ syncing ? BUG_SYNC.running : "同步历史错误" }}
          </button>
          <ConfirmButton
            severity="danger"
            :message="BUG_CLEAR.message"
            :title="BUG_CLEAR.title"
            :confirm-text="BUG_CLEAR.confirmText"
            :disabled="!total"
            @confirm="clearAllBugs"
            >{{ BUG_CLEAR.action }}</ConfirmButton
          >
        </div>

        <ErrorState v-if="error && !loading" :message="error" @retry="load" />

        <div class="table-toolbar table-toolbar--spaced">
          <ControlPager
            class="control-pager--grow"
            :page="currentPage"
            :total-pages="totalPages"
            :count="total"
            @change="goPage"
          >
            <template #lead>
              <span class="toolbar-label">显示行数</span>
              <ControlSeg
                :model-value="pageSize"
                :items="pageSizeItems"
                aria-label="每页条数"
                @update:model-value="(value) => setPageSize(Number(value))"
              />
            </template>
          </ControlPager>
        </div>

        <div v-if="selectedIds.length" class="batch-bar">
          <span class="batch-bar__count">已选 {{ selectedIds.length }} 项</span>
          <button
            type="button"
            class="control-key"
            :disabled="batching"
            @click="batchStatus('resolved')"
          >
            标记已解决
          </button>
          <button
            type="button"
            class="control-key"
            :disabled="batching"
            @click="batchStatus('ignored')"
          >
            标记已忽略
          </button>
          <button
            type="button"
            class="control-key"
            :disabled="batching"
            @click="batchStatus('open')"
          >
            重新打开
          </button>
          <button type="button" class="control-key" :disabled="batching" @click="clearSelection">
            取消选择
          </button>
        </div>

        <AppTable
          ref="tableRef"
          :columns="columns"
          :data-source="pagedItems"
          row-key="id"
          :loading="loading"
          table-layout="fixed"
          :empty-text="BUG_EMPTY_TEXT.noData"
          accent="var(--c-runner)"
          skin="flat"
          class="ac-table-wrap--clickable"
          @row-click="openDetail"
          @selection-change="onSelectionChange"
        >
          <template #cell-bug_no="{ record }">
            <BugIdentityCell :bug="record" />
          </template>

          <template #cell-category="{ record }">
            <ControlChip
              variant="type"
              :label="record.category_label"
              :tone="categoryTone(record.category)"
            />
          </template>

          <template #cell-title="{ record }">
            <span class="bug-title">{{ record.title || "—" }}</span>
          </template>

          <template #cell-task_id="{ record }">
            <button
              type="button"
              class="bug-task-id"
              :class="taskTone(record.task_status)"
              @click.stop="openTaskReport(record)"
            >
              {{ bugTaskLabel(record.task_id) }}
            </button>
          </template>

          <template #cell-created_by_name="{ record }">
            <span class="bug-owner">{{ record.created_by_name || record.created_by || "—" }}</span>
          </template>

          <template #cell-status="{ record }">
            <ControlChip
              variant="status"
              :label="record.status_label"
              :tone="statusTone(record.status)"
            />
          </template>

          <template #cell-actions="{ record }">
            <button type="button" class="control-key" @click.stop="openDetail(record)">查看</button>
          </template>

          <template #empty>
            <EmptyState icon="🐞" :text="BUG_EMPTY_TEXT.noData" :hint="BUG_EMPTY_TEXT.hint" />
          </template>
        </AppTable>
      </section>
    </div>

    <BugDetailDrawer
      v-model="drawerOpen"
      :bug="selected"
      :loading="detailLoading"
      :updating="updating"
      @status-change="changeStatus"
    />
  </div>
</template>

<style src="./index.style.css" scoped></style>
