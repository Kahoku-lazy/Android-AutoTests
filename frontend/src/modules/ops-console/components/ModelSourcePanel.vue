<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue"
import { ElMessage } from "element-plus"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import AppTable from "@/shared/components/AppTable.vue"
import ControlPager from "@/shared/components/controls/ControlPager.vue"
import ControlSearch from "@/shared/components/controls/ControlSearch.vue"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import { confirmDecision } from "@/shared/components/patterns/confirm"
import { usePagination } from "@/shared/composables/usePagination"
import { formatApiError } from "@/shared/api-client"
import { deleteModelSource, listModelSources } from "../api"
import { modelKindLabel, OPS_SOURCE_COLUMNS } from "../constants"
import type { OpsModelSource } from "../types"
import ModelSourceDialog from "./ModelSourceDialog.vue"

const emit = defineEmits<{ changed: [] }>()

const sources = ref<OpsModelSource[]>([])
const loading = ref(false)
const dialogOpen = ref(false)
const editing = ref<OpsModelSource | null>(null)
const keyword = ref("")
const pageSize = 10

const visibleSources = computed(() => {
  const q = keyword.value.trim().toLowerCase()
  if (!q) return sources.value
  return sources.value.filter((source) =>
    [
      source.name,
      source.credential_type,
      source.api_key_env,
      connectionAddress(source),
      kindsLabel(source),
    ].some((field) => (field || "").toLowerCase().includes(q)),
  )
})

const { currentPage, totalPages, pagedItems, goPage } = usePagination(visibleSources, {
  pageSize,
  options: [pageSize],
})

watch(keyword, () => goPage(1))

async function load(): Promise<void> {
  loading.value = true
  try {
    const { data } = await listModelSources()
    if (!data.status || !data.data) throw data
    sources.value = data.data.sources || []
  } catch (e) {
    ElMessage.error(formatApiError(e as never, "厂商列表加载失败"))
  } finally {
    loading.value = false
  }
}

function openCreate(): void {
  editing.value = null
  dialogOpen.value = true
}

function openEdit(source: OpsModelSource): void {
  editing.value = source
  dialogOpen.value = true
}

async function onSaved(): Promise<void> {
  await load()
  emit("changed")
}

async function remove(source: OpsModelSource): Promise<void> {
  const confirmed = await confirmDecision({
    title: "请确认",
    message: `删除厂商「${source.name}」？`,
    severity: "danger",
    confirmText: "删除",
  })
  if (!confirmed) return
  try {
    const { data } = await deleteModelSource(source.id)
    if (!data.status) throw data
    await load()
    emit("changed")
    ElMessage.success("厂商已删除")
  } catch (e) {
    ElMessage.error(formatApiError(e as never, "厂商删除失败"))
  }
}

function connectionAddress(source: OpsModelSource): string {
  const connection = source.connection || {}
  const value = connection.base_url || connection.host || connection.api_host || ""
  return value ? String(value) : "凭证默认地址"
}

function kindsLabel(source: OpsModelSource): string {
  return (source.kinds || []).map((kind) => modelKindLabel(kind)).join(" / ")
}

onMounted(() => {
  void load()
})
</script>

<template>
  <div class="source-panel">
    <div class="ops-controls">
      <ControlSearch v-model="keyword" width="sm" placeholder="搜索厂商 / 凭证类型 / 地址" />
      <DoodleBtn tone="paper" :disabled="loading" @click="openCreate">新增厂商</DoodleBtn>
      <ControlPager
        class="control-pager--grow"
        :page="currentPage"
        :total-pages="totalPages"
        :count="visibleSources.length"
        @change="goPage"
      />
    </div>
    <div class="ops-table-wrap">
      <AppTable
        :columns="OPS_SOURCE_COLUMNS"
        :data-source="pagedItems"
        row-key="id"
        :loading="loading"
        empty-text="还没有厂商配置"
        table-layout="fixed"
        accent="var(--c-ops)"
      >
        <template #cell-name="{ record }">
          <div class="source-identity">
            <span class="source-identity__name">{{ record.name }}</span>
          </div>
        </template>

        <template #cell-connection="{ record }">
          <AppTooltip :content="connectionAddress(record)">
            <span class="source-address">{{ connectionAddress(record) }}</span>
          </AppTooltip>
        </template>

        <template #cell-kinds="{ record }">
          <span class="source-kinds">{{ kindsLabel(record) }}</span>
        </template>

        <template #cell-actions="{ record }">
          <div class="ops-row-actions">
            <AppTooltip content="编辑">
              <button
                type="button"
                class="control-key control-key--icon"
                aria-label="编辑"
                @click.stop="openEdit(record)"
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
                  <path
                    d="M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z"
                  />
                  <path d="m15 5 4 4" />
                </svg>
              </button>
            </AppTooltip>
            <AppTooltip content="删除">
              <button
                type="button"
                class="control-key control-key--icon control-key--danger"
                aria-label="删除"
                @click.stop="remove(record)"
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
                  <path d="M3 6h18" />
                  <path d="M8 6V4h8v2" />
                  <path d="M19 6l-1 14H6L5 6" />
                  <path d="M10 11v6M14 11v6" />
                </svg>
              </button>
            </AppTooltip>
          </div>
        </template>

        <template #empty>
          <EmptyState
            icon="◇"
            :text="keyword.trim() ? '没有匹配的厂商' : '还没有厂商配置'"
            :hint="keyword.trim() ? '换个关键字再试' : '先新增一个厂商来源'"
          />
        </template>
      </AppTable>
    </div>
    <ModelSourceDialog v-model="dialogOpen" :source="editing" @saved="onSaved" />
  </div>
</template>

<style src="../table.style.css" scoped></style>
<style scoped>
.source-panel {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-sm);
}

.source-identity {
  display: flex;
  align-items: center;
  min-width: 0;
}

.source-identity__name {
  font-size: var(--app-size-xs);
  color: var(--app-text-primary);
}

.source-address,
.source-kinds {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: var(--app-size-xs);
  color: var(--app-text-secondary);
}
</style>
