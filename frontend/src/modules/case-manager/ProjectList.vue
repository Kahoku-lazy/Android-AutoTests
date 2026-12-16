<script setup lang="ts">
import { computed, onMounted, ref } from "vue"
import { useRouter } from "vue-router"
import type { FormInstance } from "element-plus"
import { confirmDecision } from "@/shared/components/patterns/confirm"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import SketchCard from "@/shared/components/SketchCard.vue"
import SectionDivider from "@/shared/components/SectionDivider.vue"
import FormDialog from "@/shared/components/patterns/FormDialog.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import SkeletonCard from "@/shared/components/patterns/SkeletonCard.vue"
import { useProjects } from "./composables/useProjects"
import { LIBRARY_OPTIONS, type CaseProject, type LibraryKind } from "./types"

const router = useRouter()
const {
  projects,
  loading,
  creating,
  updating,
  error,
  isEmpty,
  loadProjects,
  addProject,
  removeProject,
  editProject,
} = useProjects()

const createDialogVisible = ref(false)
const newProjectName = ref("")
const newProjectDesc = ref("")
const newLibraryKind = ref<LibraryKind>("automation")
const editDialogVisible = ref(false)
const editingProject = ref<CaseProject | null>(null)
const editProjectName = ref("")
const editProjectDesc = ref("")

const createFormRef = ref<FormInstance>()
const editFormRef = ref<FormInstance>()

const createRules = {
  name: [{ required: true, message: "请输入项目名称", trigger: "blur" }],
}

const projectGroups = computed(() =>
  LIBRARY_OPTIONS.map((option) => ({
    kind: option.value,
    label: option.label,
    items: projects.value.filter((project) => project.library_kind === option.value),
  })),
)

onMounted(() => {
  loadProjects()
})

function openCreateDialog() {
  newProjectName.value = ""
  newProjectDesc.value = ""
  newLibraryKind.value = "automation"
  createDialogVisible.value = true
}

async function confirmCreate() {
  try {
    await createFormRef.value?.validate()
  } catch {
    return
  }
  const created = await addProject(newProjectName.value, newLibraryKind.value, newProjectDesc.value)
  if (created) {
    createDialogVisible.value = false
    router.push(`/cases/projects/${created.id}`)
  }
}

function enterProject(id: number) {
  router.push(`/cases/projects/${id}`)
}

function openEditDialog(item: CaseProject) {
  editingProject.value = item
  editProjectName.value = item.name
  editProjectDesc.value = item.description || ""
  editDialogVisible.value = true
}

async function confirmEdit() {
  try {
    await editFormRef.value?.validate()
  } catch {
    return
  }
  if (!editingProject.value) return
  const updated = await editProject(
    editingProject.value.id,
    editProjectName.value,
    editProjectDesc.value,
  )
  if (updated) editDialogVisible.value = false
}

async function onDeleteProject(id: number, name: string) {
  const confirmed = await confirmDecision({
    title: "确认删除项目",
    message: `删除项目「${name}」将同时删除其下全部目录与用例，此操作不可恢复。`,
    severity: "danger",
    confirmText: "删除",
  })
  if (!confirmed) return
  await removeProject(id)
}
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell case-workbench project-list-page">
    <WorkbenchHeader
      title="用例管理"
      icon="layers"
      :icon-gradient="'linear-gradient(135deg,var(--c-case),var(--sheet-icon-accent))'"
    />

    <div v-if="loading" class="doc-body">
      <SkeletonCard variant="list" :lines="4" />
    </div>

    <ErrorState v-else-if="error" :message="error" @retry="loadProjects" />

    <div v-else class="doc-body">
      <div class="project-toolbar">
        <DoodleBtn @click="openCreateDialog">新建项目</DoodleBtn>
      </div>

      <SectionDivider class="project-divider" />
      <EmptyState
        v-if="isEmpty"
        icon="📁"
        text="还没有用例项目"
        hint="创建一个自动化或功能项目，用例直接写在这一张表里"
      >
        <DoodleBtn @click="openCreateDialog">创建项目</DoodleBtn>
      </EmptyState>

      <template v-else>
        <section v-for="group in projectGroups" :key="group.kind" class="project-group">
          <header class="project-group__head">
            <h2 class="project-group__title">{{ group.label }}项目</h2>
            <span class="project-group__count">{{ group.items.length }} 个</span>
          </header>
          <div v-if="group.items.length" class="project-grid">
            <SketchCard
              v-for="(item, index) in group.items"
              :key="item.id"
              :title="item.name"
              :description="item.description"
              :meta="`${item.library_kind === 'automation' ? '自动化' : '功能'} · ${item.case_count}/${item.case_limit} · 创建者 ${item.created_by_name || item.created_by}`"
              icon="layers"
              :seed="index"
              deletable
              delete-label="删除项目"
              editable
              edit-label="编辑项目"
              @activate="enterProject(item.id)"
              @delete="onDeleteProject(item.id, item.name)"
              @edit="openEditDialog(item)"
            />
          </div>
          <p v-else class="project-group__empty">暂无{{ group.label }}项目</p>
        </section>
      </template>
    </div>

    <FormDialog
      v-model="createDialogVisible"
      title="新建项目"
      submit-text="创建"
      :submitting="creating"
      @submit="confirmCreate"
    >
      <el-form
        ref="createFormRef"
        :model="{ name: newProjectName }"
        :rules="createRules"
        label-position="top"
      >
        <el-form-item label="库类型">
          <el-radio-group v-model="newLibraryKind">
            <el-radio-button v-for="item in LIBRARY_OPTIONS" :key="item.value" :value="item.value">
              {{ item.label }}
            </el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="项目名称" prop="name">
          <el-input
            v-model="newProjectName"
            maxlength="200"
            placeholder="例如：制冰机回归用例"
            @keyup.enter="confirmCreate"
          />
        </el-form-item>
        <el-form-item label="项目描述">
          <el-input
            v-model="newProjectDesc"
            type="textarea"
            :rows="3"
            maxlength="500"
            placeholder="可选，简要说明项目范围"
          />
        </el-form-item>
      </el-form>
    </FormDialog>

    <FormDialog
      v-model="editDialogVisible"
      title="编辑项目"
      submit-text="保存"
      :submitting="updating"
      @submit="confirmEdit"
    >
      <el-form
        ref="editFormRef"
        :model="{ name: editProjectName }"
        :rules="createRules"
        label-position="top"
      >
        <el-form-item label="项目名称" prop="name">
          <el-input
            v-model="editProjectName"
            maxlength="200"
            placeholder="例如：制冰机回归用例"
            @keyup.enter="confirmEdit"
          />
        </el-form-item>
        <el-form-item label="项目描述">
          <el-input
            v-model="editProjectDesc"
            type="textarea"
            :rows="3"
            maxlength="500"
            placeholder="可选，简要说明项目范围"
          />
        </el-form-item>
      </el-form>
    </FormDialog>
  </div>
</template>

<style scoped>
.project-list-page .doc-body {
  overflow-y: auto;
  padding: var(--app-space-lg);
}
.project-toolbar {
  display: flex;
  justify-content: flex-end;
  margin-bottom: var(--app-space-sm);
}

.project-divider {
  margin-bottom: var(--app-space-md);
}
.project-group + .project-group {
  margin-top: var(--app-space-lg);
}
.project-group__head {
  display: flex;
  align-items: baseline;
  gap: var(--app-space-sm);
  margin-bottom: var(--app-space-sm);
}
.project-group__title {
  margin: 0;
  font-family: var(--app-font);
  font-size: var(--app-size-18);
  font-weight: var(--app-font-weight-bold);
  color: var(--app-text-primary);
}
.project-group__count {
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-secondary);
}
.project-group__empty {
  margin: 0;
  font-size: var(--app-size-14);
  color: var(--app-text-secondary);
}
.project-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: var(--app-space-md);
}
</style>
