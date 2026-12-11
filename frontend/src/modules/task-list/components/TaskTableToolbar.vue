<script setup lang="ts">
import { computed } from "vue"
import ControlSelect from "@/shared/components/controls/ControlSelect.vue"
import ConfirmButton from "@/shared/components/patterns/ConfirmButton.vue"
import { TASK_STATUS_LABELS } from "../constants"

const props = defineProps<{
  workflowId: string
  statusFilter: string
  workflowOptions: { label: string; value: string }[]
  total: number
  selectedCount: number
}>()

const emit = defineEmits<{
  "update:workflowId": [value: string]
  "update:statusFilter": [value: string]
  "create": []
  "deleteSelected": []
  "clearAll": []
}>()

const STATUS_OPTIONS = ["pending", "running", "success", "failed", "interrupted", "cancelled"]

const statusOptions = computed(() =>
  STATUS_OPTIONS.map((key) => ({ label: TASK_STATUS_LABELS[key], value: key })),
)

const deleteMessage = computed(
  () => `将删除所选 ${props.selectedCount} 条任务记录，且不可恢复。确认删除？`,
)
</script>

<template>
  <div class="task-toolbar">
    <button type="button" class="control-key" @click="emit('create')">新建任务</button>
    <ControlSelect
      :model-value="workflowId"
      width="sm"
      :options="workflowOptions"
      placeholder="工作流"
      @update:model-value="(value) => emit('update:workflowId', String(value ?? 'all'))"
    />
    <ControlSelect
      :model-value="statusFilter"
      width="sm"
      clearable
      :options="statusOptions"
      placeholder="执行状态"
      @update:model-value="(value) => emit('update:statusFilter', String(value ?? ''))"
    />
    <ConfirmButton
      severity="danger"
      :message="deleteMessage"
      title="删除所选任务"
      confirm-text="删除"
      :disabled="!selectedCount"
      @confirm="emit('deleteSelected')"
      >删除所选（{{ selectedCount }}）</ConfirmButton
    >
    <ConfirmButton
      severity="danger"
      message="将删除全部任务记录，且不可恢复。确认清空？"
      title="调试 · 清空任务"
      confirm-text="清空"
      :disabled="!total"
      @confirm="emit('clearAll')"
      >调试 · 清空</ConfirmButton
    >
  </div>
</template>

<style scoped>
.task-toolbar {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  flex-wrap: wrap;
  margin-bottom: var(--app-space-md);
}
</style>
