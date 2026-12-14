<script setup lang="ts">
import { computed, ref } from "vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import FilterTabs from "@/shared/components/FilterTabs.vue"
import ControlPager from "@/shared/components/controls/ControlPager.vue"
import ControlSeg from "@/shared/components/controls/ControlSeg.vue"
import ControlSearch from "@/shared/components/controls/ControlSearch.vue"
import SectionTag from "@/shared/components/atoms/SectionTag.vue"
import KpiCard from "@/shared/components/KpiCard.vue"
import AppTable from "@/shared/components/AppTable.vue"
import ConfirmButton from "@/shared/components/patterns/ConfirmButton.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import { useReportInventory } from "./composables/useReportInventory"
import { useOpenReport } from "./composables/useOpenReport"
import {
  EMPTY_TEXT,
  KEYWORD_PLACEHOLDER,
  PAGE_HEADER,
  TABLE_COLUMNS,
  sourceClass,
  sourceLabel,
} from "./constants"
import {
  formatReportTime,
  assistantLabel,
  caseLabel,
  relationLabel,
  reportMoment,
  reportRowKey,
  verdictLabel,
} from "./helpers/report-row"
import type { ReportRow } from "./types"

const {
  total,
  summary,
  loading,
  error,
  source,
  keyword,
  dateRange,
  sourceTabs,
  PAGE_SIZE_OPTIONS,
  pageSize,
  currentPage,
  totalPages,
  pagedItems,
  setPageSize,
  goPage,
  load,
  removeSelected,
  clearAll,
} = useReportInventory()

const pageSizeItems = computed(() =>
  PAGE_SIZE_OPTIONS.map((size) => ({ label: String(size), value: size })),
)

const { openReport } = useOpenReport()

const selectedRows = ref<ReportRow[]>([])

const deleteMessage = computed(
  () =>
    `将删除所选 ${selectedRows.value.length} 份报告（含报告 JSON、截图与事件日志），且不可恢复。确认删除？`,
)

function onSelectionChange(rows: ReportRow[]) {
  selectedRows.value = rows
}

async function removeSelectedReports() {
  const result = await removeSelected(selectedRows.value)
  if (result && !result.failed) selectedRows.value = []
}

async function clearAllReports() {
  const result = await clearAll()
  if (result) selectedRows.value = []
}

function reportRowClass({ row }: { row: ReportRow }) {
  return row.view_kind === "document" ? "is-report-document" : ""
}

const columns = TABLE_COLUMNS
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell report-workbench">
    <WorkbenchHeader
      :title="PAGE_HEADER.title"
      :subtitle="PAGE_HEADER.subtitle"
      :icon="PAGE_HEADER.icon"
      :icon-gradient="PAGE_HEADER.iconGradient"
    />

    <div class="doc-body">
      <section class="doc-section report-stats">
        <div class="doc-section__header">
          <h3 class="doc-section__title">报告概览 <SectionTag>Overview</SectionTag></h3>
          <span class="doc-section__label">统计已生成的报告数量，执行完成后自动入列</span>
        </div>
        <div class="kpi-row">
          <KpiCard
            :value="summary.total_reports"
            label="报告总数"
            color="var(--c-report)"
            shape="diamond"
            skin="flat"
            :clickable="false"
          />
          <KpiCard
            :value="summary.sop_reports"
            label="SOP 报告"
            color="var(--c-ai)"
            shape="square"
            skin="flat"
            :clickable="false"
          />
          <KpiCard
            :value="summary.agent_reports"
            label="智能体报告"
            color="var(--c-case)"
            shape="triangle"
            skin="flat"
            :clickable="false"
          />
        </div>
      </section>

      <section class="doc-section report-table-section">
        <div class="doc-section__header">
          <h3 class="doc-section__title">测试报告 <SectionTag>Reports</SectionTag></h3>
          <span class="doc-section__label"
            >SOP 报告带用例与任务编号；智能体报告带助手编号与名称</span
          >
        </div>

        <div class="filter-bar">
          <FilterTabs variant="solid" :tabs="sourceTabs" v-model="source" />
          <ControlSearch v-model="keyword" width="md" :placeholder="KEYWORD_PLACEHOLDER" />
          <div class="control-search report-field--date">
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              value-format="YYYY-MM-DD"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              class="report-filter-date"
            />
          </div>
        </div>

        <div class="report-actions">
          <ConfirmButton
            severity="danger"
            :message="deleteMessage"
            title="删除所选报告"
            confirm-text="删除"
            :disabled="!selectedRows.length"
            @confirm="removeSelectedReports"
            >删除所选（{{ selectedRows.length }}）</ConfirmButton
          >
          <ConfirmButton
            severity="danger"
            message="将删除全部报告产物（含报告 JSON、截图与事件日志），且不可恢复。确认清空？"
            title="调试 · 清空报告"
            confirm-text="清空"
            :disabled="!total"
            @confirm="clearAllReports"
            >调试 · 清空</ConfirmButton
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

        <AppTable
          :columns="columns"
          :data-source="pagedItems"
          :row-key="reportRowKey"
          :loading="loading"
          table-layout="fixed"
          :empty-text="EMPTY_TEXT.noData"
          accent="var(--c-report)"
          skin="flat"
          :row-class-name="reportRowClass"
          @selection-change="onSelectionChange"
        >
          <template #cell-source="{ record }">
            <span class="report-source" :class="sourceClass(record.source)">
              {{ sourceLabel(record.source) }}
            </span>
          </template>

          <template #cell-verdict="{ record }">
            <span
              v-if="verdictLabel(record)"
              class="report-verdict"
              :class="`is-${record.verdict}`"
            >
              {{ verdictLabel(record) }}
            </span>
            <span v-else class="report-verdict is-empty">—</span>
          </template>

          <template #cell-assistant="{ record }">
            <span class="report-assistant">{{ assistantLabel(record) }}</span>
          </template>

          <template #cell-case="{ record }">
            <span class="report-case">{{ caseLabel(record) }}</span>
          </template>

          <template #cell-relation="{ record }">
            <span class="report-relation">{{ relationLabel(record) }}</span>
          </template>

          <template #cell-moment="{ record }">
            <span class="report-moment">{{ formatReportTime(reportMoment(record)) }}</span>
          </template>

          <template #cell-actions="{ record }">
            <button type="button" class="control-key" @click.stop="openReport(record)">
              查看报告
            </button>
          </template>

          <template #empty>
            <EmptyState icon="📈" :text="EMPTY_TEXT.noData" :hint="EMPTY_TEXT.hint" />
          </template>
        </AppTable>
      </section>
    </div>
  </div>
</template>

<style src="./index.style.css" scoped></style>
