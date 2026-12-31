<script setup lang="ts">
import AppTable from "@/shared/components/AppTable.vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import SheetGroupCell from "./SheetGroupCell.vue"
import CaseChip from "./CaseChip.vue"
import { businessLabel, isGroupHeader, priorityTone, stepSummary } from "../helpers/sheet"
import type { SheetDisplayRow } from "../helpers/sheet"
import { formatDateTime, formatRelativeTime } from "@/shared/helpers/datetime"
import type { CaseRow } from "../types"

const props = withDefaults(
  defineProps<{
    rows: SheetDisplayRow[]

    columns: Record<string, unknown>[]

    dirtyIds: Set<string>

    copyingId?: string | null
  }>(),
  { copyingId: null },
)

const emit = defineEmits<{
  open: [row: CaseRow]
  copy: [row: CaseRow]
}>()

function spanMethod({ row, columnIndex }: { row: SheetDisplayRow; columnIndex: number }) {
  if (!isGroupHeader(row)) return undefined
  return (columnIndex === 0 ? [1, props.columns.length] : [0, 0]) as [number, number]
}

function rowClassName({ row }: { row: SheetDisplayRow }) {
  if (isGroupHeader(row)) return "is-case-group"
  return props.dirtyIds.has(row.id) ? "is-case-dirty" : ""
}
</script>

<template>
  <AppTable
    :columns="columns"
    :data-source="rows"
    row-key="id"
    accent="var(--c-case)"
    skin="flat"
    height="100%"
    :span-method="spanMethod"
    :row-class-name="rowClassName"
    @row-click="emit('open', $event)"
  >
    <template #cell-id="{ row }">
      <SheetGroupCell v-if="isGroupHeader(row)" :name="row.__group" :count="row.__count" />
      <AppTooltip v-else :content="row.id"
        ><code class="case-id">{{ row.id }}</code></AppTooltip
      >
    </template>
    <template #cell-priority="{ row }">
      <SheetGroupCell v-if="isGroupHeader(row)" :name="row.__group" :count="row.__count" />
      <CaseChip v-else :tone="priorityTone(row.priority)" :text="row.priority" />
    </template>
    <template #cell-system="{ row }">
      <SheetGroupCell v-if="isGroupHeader(row)" :name="row.__group" :count="row.__count" />
      <CaseChip
        v-else
        tone="system"
        :text="row.system"
        :hint="row.system === 'IOS' ? 'IOS 暂不支持执行' : ''"
      />
    </template>
    <template #cell-business_type="{ row }">
      <SheetGroupCell v-if="isGroupHeader(row)" :name="row.__group" :count="row.__count" />
      <CaseChip v-else tone="business" :text="businessLabel(row.business_type)" />
    </template>
    <template #cell-module="{ row }">
      <SheetGroupCell v-if="isGroupHeader(row)" :name="row.__group" :count="row.__count" />
      <span v-else class="case-text">{{ row.module || "—" }}</span>
    </template>
    <template #cell-title="{ row }">
      <SheetGroupCell v-if="isGroupHeader(row)" :name="row.__group" :count="row.__count" />
      <AppTooltip v-else :content="row.title">
        <span class="case-title">{{ row.title }}</span>
      </AppTooltip>
    </template>
    <template #cell-steps="{ row }">
      <SheetGroupCell v-if="isGroupHeader(row)" :name="row.__group" :count="row.__count" />
      <CaseChip v-else tone="steps" :text="stepSummary(row.steps?.length ?? row.step_count)" />
    </template>
    <template #cell-updated_at="{ row }">
      <SheetGroupCell v-if="isGroupHeader(row)" :name="row.__group" :count="row.__count" />
      <AppTooltip v-else :content="formatDateTime(row.updated_at)">
        <span class="case-time">
          {{ formatRelativeTime(row.updated_at) }}
        </span>
      </AppTooltip>
    </template>
    <template #cell-actions="{ row }">
      <div v-if="!isGroupHeader(row)" class="case-actions">
        <DoodleBtn
          tone="paper"
          :disabled="Boolean(copyingId)"
          :loading="copyingId === row.id"
          @click.stop="emit('copy', row)"
        >
          复制
        </DoodleBtn>
        <DoodleBtn tone="paper" @click.stop="emit('open', row)">编辑</DoodleBtn>
      </div>
    </template>
  </AppTable>
</template>

<style scoped>
.case-id {
  font-family: var(--app-font-mono);
  font-size: var(--app-size-md);
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-secondary);
  white-space: nowrap;
}

.case-title {
  display: block;
  font-size: var(--app-size-md);
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-primary);
}

.case-text {
  font-size: var(--app-size-md);
  color: var(--app-text-primary);
}

.case-time {
  font-size: var(--app-size-14);
  color: var(--app-text-secondary);
  white-space: nowrap;
}

.case-actions {
  display: inline-flex;
  align-items: center;
  gap: var(--app-space-xs);
}
</style>
