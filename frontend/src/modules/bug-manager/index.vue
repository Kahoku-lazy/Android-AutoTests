<script setup lang="ts">
import { ref } from "vue"
import { ElMessage } from "element-plus"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import FilterTabs from "@/shared/components/FilterTabs.vue"
import KpiCard from "@/shared/components/KpiCard.vue"
import AppTable from "@/shared/components/AppTable.vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import BugDetailDrawer from "./components/BugDetailDrawer.vue"
import BugDistributionChart from "./components/BugDistributionChart.vue"
import BugIdentityCell from "./components/BugIdentityCell.vue"
import { getBug, updateBugStatus } from "./api"
import { useBugList } from "./composables/useBugList"
import {
  BUG_EMPTY_TEXT,
  BUG_KEYWORD_PLACEHOLDER,
  BUG_PAGE_HEADER,
  BUG_STATUS_OPTIONS,
  BUG_STATUS_PLACEHOLDER,
  BUG_SYNC,
  BUG_TABLE_COLUMNS,
  bugCategoryClass,
  bugStatusClass,
  bugTaskLabel,
} from "./constants"
import type { BugStatus, BugTicket } from "./types"

const {
  summary,
  total,
  loading,
  syncing,
  error,
  category,
  status,
  keyword,
  categoryTabs,
  PAGE_SIZE_OPTIONS,
  pageSize,
  currentPage,
  totalPages,
  pagedItems,
  setPageSize,
  goPage,
  load,
  sync,
} = useBugList()

const columns = BUG_TABLE_COLUMNS
const drawerOpen = ref(false)
const selected = ref<BugTicket | null>(null)
const detailLoading = ref(false)
const updating = ref(false)

async function openDetail(row: BugTicket) {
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
          <h3 class="doc-section__title">BUG 概览 <span class="doc-tag">Overview</span></h3>
          <span class="doc-section__label">按任务类型分开统计，处理状态实时更新</span>
        </div>
        <div class="kpi-row">
          <KpiCard
            :value="summary.total"
            label="全部 BUG"
            color="var(--c-report)"
            shape="diamond"
            :clickable="false"
          />
          <KpiCard
            :value="summary.ui_automation"
            label="UI 自动化"
            color="var(--c-ai)"
            shape="square"
            :clickable="false"
          />
          <KpiCard
            :value="summary.case_authoring"
            label="测试用例编写"
            color="var(--c-case)"
            shape="triangle"
            :clickable="false"
          />
          <KpiCard
            :value="summary.open"
            label="待处理"
            color="var(--c-runner)"
            shape="circle"
            :clickable="false"
          />
        </div>
      </section>

      <section class="doc-section bug-distribution">
        <div class="doc-section__header">
          <h3 class="doc-section__title">BUG 分布 <span class="doc-tag">Distribution</span></h3>
          <span class="doc-section__label">处理状态与任务类型拆分，随筛选结果同步</span>
        </div>
        <BugDistributionChart :summary="summary" />
      </section>

      <section class="doc-section bug-table-section">
        <div class="filter-bar">
          <FilterTabs
            class="bug-category-tabs"
            variant="solid"
            :tabs="categoryTabs"
            v-model="category"
          />
          <div class="control-search bug-field">
            <el-input
              v-model="keyword"
              :placeholder="BUG_KEYWORD_PLACEHOLDER"
              clearable
              class="bug-filter-input"
            />
          </div>
          <div class="control-select bug-field--status">
            <el-select
              v-model="status"
              :placeholder="BUG_STATUS_PLACEHOLDER"
              clearable
              class="bug-filter-status"
            >
              <el-option
                v-for="option in BUG_STATUS_OPTIONS"
                :key="option.value"
                :label="option.label"
                :value="option.value"
              />
            </el-select>
          </div>
        </div>

        <ErrorState v-if="error && !loading" :message="error" @retry="load" />

        <div class="table-toolbar">
          <span class="toolbar-label">显示行数</span>
          <div class="page-size-btns">
            <button
              v-for="size in PAGE_SIZE_OPTIONS"
              :key="size"
              type="button"
              class="page-size-btn"
              :class="{ active: pageSize === size }"
              @click="setPageSize(size)"
            >
              {{ size }}
            </button>
          </div>
          <span class="page-info">
            第 {{ currentPage }} / {{ totalPages }} 页 · 共 {{ total }} 条
          </span>
          <div class="page-nav bug-page-nav">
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
          <button type="button" class="control-key" :disabled="syncing" @click="sync">
            {{ syncing ? BUG_SYNC.running : "同步历史错误" }}
          </button>
        </div>

        <AppTable
          :columns="columns"
          :data-source="pagedItems"
          row-key="id"
          :loading="loading"
          table-layout="fixed"
          :empty-text="BUG_EMPTY_TEXT.noData"
          accent="var(--c-runner)"
          class="bug-table"
          @row-click="openDetail"
        >
          <template
            v-for="col in columns"
            :key="`head-${col.dataIndex}`"
            v-slot:[`header-${col.dataIndex}`]
          >
            <span class="th-ico" aria-hidden="true">{{ col.icon }}</span>{{ col.title }}
          </template>

          <template #cell-bug_no="{ record }">
            <BugIdentityCell :bug="record" />
          </template>

          <template #cell-category="{ record }">
            <span class="bug-badge" :class="bugCategoryClass(record.category)">
              {{ record.category_label }}
            </span>
          </template>

          <template #cell-title="{ record }">
            <span class="bug-title">{{ record.title || "—" }}</span>
          </template>

          <template #cell-task_id="{ record }">
            <span class="bug-task-id">{{ bugTaskLabel(record.task_id) }}</span>
          </template>

          <template #cell-status="{ record }">
            <span class="bug-status" :class="bugStatusClass(record.status)">
              {{ record.status_label }}
            </span>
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
