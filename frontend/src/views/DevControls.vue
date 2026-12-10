<script setup lang="ts">
import { computed, ref } from "vue"
import AppCard from "@/shared/components/AppCard.vue"
import AppTable from "@/shared/components/AppTable.vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import ControlPager from "@/shared/components/controls/ControlPager.vue"
import ControlSearch from "@/shared/components/controls/ControlSearch.vue"
import ControlSeg from "@/shared/components/controls/ControlSeg.vue"
import ControlSelect from "@/shared/components/controls/ControlSelect.vue"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import FilterTabs from "@/shared/components/FilterTabs.vue"
import KpiCard from "@/shared/components/KpiCard.vue"
import SketchCard from "@/shared/components/SketchCard.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import SkeletonCard from "@/shared/components/patterns/SkeletonCard.vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"

const page = ref(2)
const singlePage = ref(1)
const pageSize = ref(10)
const search = ref("")
const kind = ref("chat")
const tab = ref("all")
const solidTab = ref("all")
const boxedTab = ref("all")

const sizeItems = [
  { label: "10", value: 10 },
  { label: "20", value: 20 },
  { label: "50", value: 50 },
]

const selectOptions = [
  { label: "聊天", value: "chat" },
  { label: "向量", value: "embedding" },
]

const tabItems = [
  { key: "all", label: "全部", count: 3 },
  { key: "sop", label: "SOP", count: 2 },
  { key: "agent", label: "智能体", count: 1 },
]

const segItems = [
  { label: "全部", value: "all" },
  { label: "SOP", value: "sop" },
  { label: "智能体", value: "agent" },
]

const tableColumns = [
  { title: "名称", dataIndex: "name", minWidth: 180 },
  { title: "状态", dataIndex: "status", width: 120 },
  { title: "备注", dataIndex: "note", minWidth: 200 },
]

const tableRows = [
  { id: 1, name: "示例行 A", status: "通过", note: "唯一 flat 皮肤" },
  { id: 2, name: "示例行 B", status: "失败", note: "无外阴影" },
]

const tone = computed<"info" | "neutral">(() => (kind.value === "chat" ? "info" : "neutral"))

function noop(): void {}
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell">
    <WorkbenchHeader title="控件看板" subtitle="组件池与类池的目录，仅开发环境可见" icon="layout" />
    <div class="doc-body dev-controls">
      <section class="control-block">
        <h3>按键 / Key</h3>
        <div class="row">
          <button type="button" class="control-key">普通</button>
          <button type="button" class="control-key control-key--primary">主操作</button>
          <button type="button" class="control-key control-key--success">成功</button>
          <button type="button" class="control-key control-key--danger">危险</button>
          <button type="button" class="control-key control-key--sm">小号</button>
          <button type="button" class="control-key control-key--lg">大号</button>
          <AppTooltip content="编辑">
            <button type="button" class="control-key control-key--icon" aria-label="编辑">
              <svg
                class="control-key__icon"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                aria-hidden="true"
              >
                <path d="M4 20h16M6 16l10-10 4 4L10 20H6z" />
              </svg>
            </button>
          </AppTooltip>
        </div>
      </section>

      <section class="control-block">
        <h3>手稿按键 / DoodleBtn</h3>
        <div class="row">
          <DoodleBtn>普通</DoodleBtn>
          <DoodleBtn tone="danger">危险</DoodleBtn>
          <DoodleBtn disabled>禁用</DoodleBtn>
          <DoodleBtn loading>加载中</DoodleBtn>
        </div>
      </section>

      <section class="control-block">
        <h3>表格 / Table</h3>
        <AppTable :columns="tableColumns" :data-source="tableRows" row-key="id" />
      </section>

      <section class="control-block">
        <h3>标签 / Chip · type</h3>
        <div class="row">
          <ControlChip variant="type" tone="info" label="UI 自动化" />
          <ControlChip variant="type" tone="warning" label="测试用例编写" />
          <ControlChip variant="type" tone="neutral" label="需求拆解" />
        </div>
      </section>

      <section class="control-block">
        <h3>标签 / Chip · status</h3>
        <div class="row">
          <ControlChip variant="status" tone="running" dot label="执行中" />
          <ControlChip variant="status" tone="success" dot label="通过" />
          <ControlChip variant="status" tone="warning" label="待确认" />
          <ControlChip variant="status" tone="danger" dot label="失败" />
          <ControlChip variant="status" tone="neutral" label="已停用" />
        </div>
      </section>

      <section class="control-block">
        <h3>输入 / Search · Select</h3>
        <div class="row">
          <ControlSearch v-model="search" width="sm" placeholder="搜索 · sm" />
          <ControlSearch v-model="search" width="md" placeholder="搜索 · md" />
          <ControlSearch v-model="search" width="full" placeholder="搜索 · full" />
          <ControlSelect v-model="kind" width="sm" :options="selectOptions" />
          <ControlSelect v-model="kind" width="md" :options="selectOptions" />
        </div>
      </section>

      <section class="control-block">
        <h3>分页 / Pager</h3>
        <ControlPager
          :page="page"
          :total-pages="5"
          :count="120"
          @change="(value) => (page = value)"
        >
          <template #lead>
            <ControlSeg
              :model-value="pageSize"
              :items="sizeItems"
              aria-label="每页条数"
              @update:model-value="(value) => (pageSize = Number(value))"
            />
          </template>
        </ControlPager>
        <ControlPager :page="singlePage" :total-pages="1" :count="3" />
      </section>

      <section class="control-block">
        <h3>分段 / Seg</h3>
        <div class="row">
          <ControlSeg v-model="pageSize" :items="sizeItems" aria-label="每页条数" />
          <ControlSeg v-model="tab" :items="segItems" aria-label="示例分段" />
        </div>
      </section>

      <section class="control-block">
        <h3>页签 / Tabs · default</h3>
        <FilterTabs :tabs="tabItems" v-model="tab" />
      </section>

      <section class="control-block">
        <h3>页签 / Tabs · solid</h3>
        <FilterTabs :tabs="tabItems" v-model="solidTab" variant="solid" />
      </section>

      <section class="control-block">
        <h3>页签 / Tabs · boxed</h3>
        <FilterTabs :tabs="tabItems" v-model="boxedTab" variant="boxed" accent="var(--c-case)" />
      </section>

      <section class="control-block">
        <h3>卡片 / Card</h3>
        <div class="row row--cards">
          <AppCard>
            <p class="dev-hint">AppCard 默认插槽</p>
          </AppCard>
          <KpiCard :value="128" label="KPI 指标" color="var(--c-dashboard)" :clickable="false" />
          <SketchCard
            title="Sketch 卡片"
            description="手绘卡片示例"
            meta="meta"
            :deletable="false"
          />
        </div>
      </section>

      <section class="control-block">
        <h3>卡片 / Surface</h3>
        <div class="row row--cards">
          <div class="surface dev-surface">surface</div>
          <div class="surface surface--dashed dev-surface">dashed</div>
          <div class="surface surface--sketch dev-surface">sketch</div>
          <div class="surface surface--flat dev-surface">flat</div>
        </div>
      </section>

      <section class="control-block">
        <h3>状态 / Patterns</h3>
        <div class="row row--states">
          <EmptyState icon="📄" text="暂无数据" hint="空态示例" />
          <ErrorState message="加载失败示例" @retry="noop" />
          <SkeletonCard :lines="3" />
        </div>
        <div class="row">
          <ControlChip variant="type" :label="kind === 'chat' ? '聊天' : '向量'" :tone="tone" />
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.dev-controls {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-lg);
}

.control-block {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-sm);
  padding: var(--app-space-md);
  border: var(--stroke-hairline) solid var(--app-border-subtle);
  background: var(--app-bg-card);
}

.control-block h3 {
  margin: 0;
  font-size: var(--app-size-sm);
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-tertiary);
}

.row {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  flex-wrap: wrap;
}

.row--cards {
  align-items: flex-start;
}

.dev-surface {
  padding: var(--app-space-md);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-bold);
}

.row--states {
  align-items: stretch;
}

.dev-hint {
  font-size: var(--app-size-xs);
  color: var(--app-text-tertiary);
}
</style>
