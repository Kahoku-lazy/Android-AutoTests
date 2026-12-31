<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from "vue"
import { ElMessage } from "element-plus"
import { confirmDecision } from "@/shared/components/patterns/confirm"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import ControlPager from "@/shared/components/controls/ControlPager.vue"
import ControlSearch from "@/shared/components/controls/ControlSearch.vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import AppTable from "@/shared/components/AppTable.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import SkeletonCard from "@/shared/components/patterns/SkeletonCard.vue"
import { usePagination } from "@/shared/composables/usePagination"
import { formatApiError } from "@/shared/api-client"
import ModelCredentialDialog from "./components/ModelCredentialDialog.vue"
import {
  deleteCredentialModel,
  listCredentialModels,
  updateCredentialModelClassification,
} from "./api"
import { formatDateTime } from "./helpers/datetime"
import {
  apiProtocolLabel,
  isKnownModelClassForOtherKind,
  MODEL_KIND_OPTIONS,
  modelClassOptions,
  OPS_CREDENTIAL_MODEL_COLUMNS,
  OPS_MODEL_PAGE_SIZE,
  OPS_PAGE_ICON,
  OPS_PAGE_ICON_GRADIENT,
} from "./constants"
import type { OpsCredentialModelRow } from "./types"

const rows = ref<OpsCredentialModelRow[]>([])
const loading = ref(false)
const loaded = ref(false)
const error = ref("")
const keyword = ref("")
const credentialOpen = ref(false)
const savingKeys = ref<Record<string, boolean>>({})
const savedClassifications = new Map<
  string,
  {
    model_kind: string
    model_class: string
    dimensions: number | null
  }
>()

const hasFilter = computed(() => Boolean(keyword.value.trim()))

const visibleRows = computed(() => {
  const q = keyword.value.trim().toLowerCase()
  return rows.value.filter((row) => {
    if (!q) return true
    return [
      row.model_id,
      row.display_name,
      row.credential_name,
      row.model_kind,
      row.model_class,
      apiProtocolLabel(row.api_protocol),
      row.base_url,
      row.owned_by,
      row.api_key_hint,
    ].some((field) => String(field || "").toLowerCase().includes(q))
  })
})

const { currentPage, totalPages, pagedItems, goPage } = usePagination(visibleRows, {
  pageSize: OPS_MODEL_PAGE_SIZE,
  options: [OPS_MODEL_PAGE_SIZE],
})

watch(keyword, () => goPage(1))

async function load(): Promise<void> {
  loading.value = true
  error.value = ""
  try {
    const { data } = await listCredentialModels()
    if (!data.status || !data.data) throw data
    rows.value = data.data.rows || []
    savedClassifications.clear()
    for (const row of rows.value) {
      if (row.id == null) continue
      savedClassifications.set(row.row_key, {
        model_kind: row.model_kind || "",
        model_class: row.model_class || "",
        dimensions: row.dimensions ?? null,
      })
    }
    loaded.value = true
  } catch (e) {
    error.value = formatApiError(e as never, "模型配置加载失败")
  } finally {
    loading.value = false
  }
}

function isSavingClassification(row: OpsCredentialModelRow): boolean {
  return Boolean(savingKeys.value[row.row_key])
}

async function saveClassification(row: OpsCredentialModelRow): Promise<void> {
  if (row.id == null || isSavingClassification(row)) return
  const next = {
    model_kind: String(row.model_kind || "").trim(),
    model_class: String(row.model_class || "").trim(),
    dimensions: row.model_kind === "embedding" ? row.dimensions ?? null : null,
  }
  const previous = savedClassifications.get(row.row_key) || {
    model_kind: "",
    model_class: "",
    dimensions: null,
  }
  if (
    previous.model_kind === next.model_kind &&
    previous.model_class === next.model_class &&
    previous.dimensions === next.dimensions
  ) {
    return
  }
  savingKeys.value = { ...savingKeys.value, [row.row_key]: true }
  try {
    const { data } = await updateCredentialModelClassification(row.id, next)
    if (!data.status || !data.data) throw data
    row.model_kind = data.data.model_kind
    row.model_class = data.data.model_class
    row.dimensions = data.data.dimensions ?? next.dimensions
    savedClassifications.set(row.row_key, {
      model_kind: row.model_kind,
      model_class: row.model_class,
      dimensions: row.dimensions,
    })
    ElMessage.success("模型分类已更新")
  } catch (e) {
    row.model_kind = previous.model_kind
    row.model_class = previous.model_class
    row.dimensions = previous.dimensions
    ElMessage.error(formatApiError(e as never, "模型分类保存失败"))
  } finally {
    const remaining = { ...savingKeys.value }
    delete remaining[row.row_key]
    savingKeys.value = remaining
  }
}

function onModelKindChange(row: OpsCredentialModelRow): void {
  if (isKnownModelClassForOtherKind(row.model_kind, row.model_class)) {
    row.model_class = ""
  }
  void saveClassification(row)
}

async function removeModel(row: OpsCredentialModelRow): Promise<void> {
  if (row.id == null) return
  const confirmed = await confirmDecision({
    title: "请确认",
    message: `删除模型「${row.model_id}」？`,
    severity: "danger",
    confirmText: "删除",
  })
  if (!confirmed) return
  try {
    const { data } = await deleteCredentialModel(row.id)
    if (!data.status || !data.data) throw data
    ElMessage.success(
      data.data.credential_deleted
        ? "模型已删除，该凭证下已无模型，凭证也已自动删除"
        : "模型已删除",
    )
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
  <div class="doc-page doc-page--fixed wb-shell ops-workbench model-config-page">
    <WorkbenchHeader
      class="model-config-heading"
      title="模型配置"
      :icon="OPS_PAGE_ICON"
      :icon-gradient="OPS_PAGE_ICON_GRADIENT"
    />
    <div class="doc-body">
      <section class="ops-section">
        <div class="ops-controls">
          <ControlSearch
            v-model="keyword"
            width="md"
            placeholder="搜索模型 / 凭证 / API 地址 / 归属方"
          >
            <template #prefix>
              <svg
                class="model-search-icon"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.8"
                stroke-linecap="round"
                aria-hidden="true"
              >
                <circle cx="11" cy="11" r="7" />
                <path d="m20 20-3.2-3.2" />
              </svg>
            </template>
          </ControlSearch>
          <button
            type="button"
            class="control-key model-credential-key"
            @click="credentialOpen = true"
          >
            配置模型
          </button>
          <ControlPager
            class="control-pager--grow"
            :page="currentPage"
            :total-pages="totalPages"
            :count="visibleRows.length"
            @change="goPage"
          />
        </div>

        <ErrorState v-if="error && !loaded" :message="error" @retry="load" />
        <SkeletonCard v-else-if="loading && !loaded" variant="list" :lines="5" />
        <div v-else class="ops-table-wrap model-config-table-wrap">
          <AppTable
            :columns="OPS_CREDENTIAL_MODEL_COLUMNS"
            :data-source="pagedItems"
            row-key="row_key"
            :loading="loading"
            empty-text="还没有配置模型"
            border
            table-layout="fixed"
            accent="var(--c-ops)"
          >
            <template #cell-model_id="{ record }">
              <span class="model-merged__mono">{{ record.model_id || "—" }}</span>
            </template>

            <template #cell-display_name="{ record }">
              <span>{{ record.display_name || "—" }}</span>
            </template>

            <template #cell-model_kind="{ record }">
              <el-select
                v-if="record.id !== null"
                v-model="record.model_kind"
                class="model-merged__select"
                placeholder="选择模型族"
                clearable
                :disabled="isSavingClassification(record)"
                @change="onModelKindChange(record)"
              >
                <el-option
                  v-for="option in MODEL_KIND_OPTIONS"
                  :key="option.value"
                  :label="option.label"
                  :value="option.value"
                />
              </el-select>
              <span v-else>—</span>
            </template>

            <template #cell-model_class="{ record }">
              <el-select
                v-if="record.id !== null"
                v-model="record.model_class"
                class="model-merged__select model-merged__mono"
                placeholder="选择或输入实现标识"
                clearable
                filterable
                allow-create
                default-first-option
                :disabled="isSavingClassification(record)"
                @change="saveClassification(record)"
              >
                <el-option
                  v-for="option in modelClassOptions(record.model_kind, record.model_class)"
                  :key="option.value"
                  :label="option.label"
                  :value="option.value"
                />
              </el-select>
            </template>

            <template #cell-credential_name="{ record }">
              <span>{{ record.credential_name }}</span>
            </template>

            <template #cell-dimensions="{ record }">
              <el-input
                v-if="record.id !== null && record.model_kind === 'embedding'"
                :model-value="record.dimensions ?? ''"
                type="number"
                min="1"
                placeholder="维度"
                :disabled="isSavingClassification(record)"
                @update:model-value="
                  record.dimensions =
                    $event === '' || $event == null ? null : Number($event)
                "
                @blur="saveClassification(record)"
              />
              <span v-else>—</span>
            </template>

            <template #cell-api_protocol="{ record }">
              <span>{{ apiProtocolLabel(record.api_protocol) }}</span>
            </template>

            <template #cell-base_url="{ record }">
              <span class="model-merged__url">{{ record.base_url || "—" }}</span>
            </template>

            <template #cell-owned_by="{ record }">
              <span>{{ record.owned_by || "—" }}</span>
            </template>

            <template #cell-fetched_at="{ record }">
              <time v-if="record.fetched_at" :datetime="record.fetched_at">
                {{ formatDateTime(record.fetched_at) }}
              </time>
              <span v-else>—</span>
            </template>

            <template #cell-actions="{ record }">
              <div class="model-merged__actions">
                <AppTooltip v-if="record.id !== null" content="删除">
                  <button
                    type="button"
                    class="control-key control-key--icon control-key--danger"
                    aria-label="删除"
                    @click.stop="removeModel(record)"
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
                <span v-else>—</span>
              </div>
            </template>

            <template #empty>
              <EmptyState
                icon="◇"
                :text="hasFilter ? '没有匹配的模型' : '还没有配置模型'"
                :hint="hasFilter ? '换个关键字再试' : '点击「配置模型」填写凭证信息并加载模型'"
              />
            </template>
          </AppTable>
        </div>
      </section>
    </div>

    <ModelCredentialDialog v-model="credentialOpen" @saved="load" />
  </div>
</template>

<style src="./table.style.css" scoped></style>
<style src="./index.style.css" scoped></style>
<style src="./model-configs.style.css" scoped></style>
