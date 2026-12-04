<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from "vue"
import { ElMessage } from "element-plus"
import { confirmDecision } from "@/shared/components/patterns/confirm"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import AppTable from "@/shared/components/AppTable.vue"
import FilterTabs from "@/shared/components/FilterTabs.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import SkeletonCard from "@/shared/components/patterns/SkeletonCard.vue"
import { usePagination } from "@/shared/composables/usePagination"
import { formatApiError } from "@/shared/api-client"
import ModelEditorDrawer from "./components/ModelEditorDrawer.vue"
import OpsModelAddressCell from "./components/OpsModelAddressCell.vue"
import OpsModelIdentityCell from "./components/OpsModelIdentityCell.vue"
import { deleteModelConfig, listModelConfigs } from "./api"
import {
  modelKindClass,
  modelKindLabel,
  OPS_DEFAULT_MODEL_KIND,
  OPS_MODEL_COLUMNS,
  OPS_MODEL_KIND_TABS,
  OPS_MODEL_PAGE_SIZE,
  OPS_PAGE_ICON,
  OPS_PAGE_ICON_GRADIENT,
} from "./constants"
import type { OpsModelConfig, OpsModelKind } from "./types"

const configs = ref<OpsModelConfig[]>([])
const loading = ref(false)
const loaded = ref(false)
const error = ref("")
const keyword = ref("")
const kindFilter = ref<OpsModelKind | "all">("all")
const editorOpen = ref(false)
const editing = ref<OpsModelConfig | null>(null)

const hasFilter = computed(() => Boolean(keyword.value.trim()) || kindFilter.value !== "all")

const visibleConfigs = computed(() => {
  const q = keyword.value.trim().toLowerCase()
  return configs.value.filter((row) => {
    const kind = row.model_kind || OPS_DEFAULT_MODEL_KIND
    if (kindFilter.value !== "all" && kind !== kindFilter.value) return false
    if (!q) return true
    return [
      row.model_name,
      row.provider,
      modelKindLabel(row.model_kind),
      row.api_key_env,
      row.base_url,
    ].some((field) => (field || "").toLowerCase().includes(q))
  })
})

const { currentPage, totalPages, pagedItems, goPage } = usePagination(visibleConfigs, {
  pageSize: OPS_MODEL_PAGE_SIZE,
  options: [OPS_MODEL_PAGE_SIZE],
})

watch([keyword, kindFilter], () => goPage(1))

function setKindFilter(value: string): void {
  kindFilter.value = value as OpsModelKind | "all"
}

async function load(): Promise<void> {
  loading.value = true
  error.value = ""
  try {
    const { data } = await listModelConfigs()
    if (!data.status || !data.data) throw data
    configs.value = data.data.configs || []
    loaded.value = true
  } catch (e) {
    error.value = formatApiError(e as never, "模型配置加载失败")
  } finally {
    loading.value = false
  }
}

function openCreate(): void {
  editing.value = null
  editorOpen.value = true
}

function openEdit(row: OpsModelConfig): void {
  editing.value = row
  editorOpen.value = true
}

async function remove(row: OpsModelConfig): Promise<void> {
  const confirmed = await confirmDecision({
    title: "请确认",
    message: `删除模型「${row.model_name}」？`,
    severity: "danger",
    confirmText: "删除",
  })
  if (!confirmed) return
  try {
    const { data } = await deleteModelConfig(row.id)
    if (!data.status) throw data
    ElMessage.success("已删除")
    await load()
  } catch (e) {
    ElMessage.error(formatApiError(e as never, "删除失败"))
  }
}

onMounted(() => {
  void load()
  void nextTick().then(refreshIcons)
})

function refreshIcons(): void {
  if (window.lucide) window.lucide.createIcons()
}
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell ops-workbench">
    <WorkbenchHeader
      title="模型配置"
      :icon="OPS_PAGE_ICON"
      :icon-gradient="OPS_PAGE_ICON_GRADIENT"
    />
    <div class="doc-body">
      <section class="ops-section">
        <div class="ops-toolbar">
          <button type="button" class="control-key control-key--primary" @click="openCreate">
            新建模型
          </button>
          <span class="ops-hint">只存环境变量名，不存密钥明文 · 一个密钥可挂多个模型</span>
        </div>

        <div class="ops-controls">
          <FilterTabs
            variant="solid"
            :tabs="OPS_MODEL_KIND_TABS"
            :model-value="kindFilter"
            @update:model-value="setKindFilter"
          />
          <div class="control-search mcfg-search">
            <el-input
              v-model="keyword"
              placeholder="搜索厂商 / 模型名 / 地址"
              clearable
              size="small"
            />
          </div>
          <div class="ops-page-nav">
            <span class="ops-page-info">
              第 {{ currentPage }} / {{ totalPages }} 页 · 共 {{ visibleConfigs.length }} 条
            </span>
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

        <ErrorState v-if="error && !loaded" :message="error" @retry="load" />
        <SkeletonCard v-else-if="loading && !loaded" variant="list" :lines="5" />
        <div v-else class="ops-table-wrap">
          <AppTable
            :columns="OPS_MODEL_COLUMNS"
            :data-source="pagedItems"
            row-key="id"
            :loading="loading"
            empty-text="还没有模型配置"
            table-layout="fixed"
            accent="var(--c-ops)"
          >
            <template #cell-model="{ record }">
              <OpsModelIdentityCell :config="record" />
            </template>

            <template #cell-model_kind="{ record }">
              <span :class="modelKindClass(record.model_kind)">{{
                modelKindLabel(record.model_kind)
              }}</span>
            </template>

            <template #cell-base_url="{ record }">
              <OpsModelAddressCell :config="record" />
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
                :text="hasFilter ? '没有匹配的模型' : '还没有模型配置'"
                :hint="hasFilter ? '换个关键字或类型再试' : '先建一条，智能体页才能选择'"
              />
            </template>
          </AppTable>
        </div>
      </section>
    </div>

    <ModelEditorDrawer v-model="editorOpen" :config="editing" @saved="load" />
  </div>
</template>

<style src="./table.style.css" scoped></style>
<style src="./index.style.css" scoped></style>
<style src="./model-configs.style.css" scoped></style>
