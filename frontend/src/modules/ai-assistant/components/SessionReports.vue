<script setup lang="ts">
import type { AssistantCard, ThreadLog } from "../types"

defineProps<{
  logs: ThreadLog[]
  loading: boolean
  error: string
  groupedLogs: [string, ThreadLog[]][]
  assistantById: (id: string) => AssistantCard | null
  assistantName: (id: string) => string
  markerVars: (marker: string) => Record<string, string>
}>()

const emit = defineEmits<{
  close: []
  open: [reportId: string]
}>()
</script>

<template>
  <aside class="session-reports">
    <div class="session-reports__head">
      <div>
        <strong>运行报告</strong>
        <span>按回答它的助手分开保存</span>
      </div>
      <button type="button" class="session-report-x" @click="emit('close')">×</button>
    </div>
    <div class="session-reports__body">
      <p v-if="loading" class="session-empty">正在加载报告…</p>
      <p v-else-if="error" class="session-empty">{{ error }}</p>
      <p v-else-if="!logs.length" class="session-empty">这个会话还没有报告。</p>
      <template v-else>
        <div v-for="[assistantId, rows] in groupedLogs" :key="assistantId" class="report-group">
          <div class="report-group__head">
            <span
              class="report-dot"
              :style="markerVars(assistantById(assistantId)?.marker || 'teal')"
            />
            <strong>{{ assistantName(assistantId) }}</strong>
            <span>{{ rows.length }} 份</span>
          </div>
          <button
            v-for="row in rows"
            :key="row.report_id || row.summary"
            type="button"
            class="report-item"
            :disabled="row.writing || !row.report_id"
            @click="emit('open', row.report_id)"
          >
            <span>{{ row.summary || "运行报告" }}</span>
            <em>{{ row.writing ? "还在写" : row.created_at }}</em>
          </button>
        </div>
      </template>
    </div>
  </aside>
</template>
