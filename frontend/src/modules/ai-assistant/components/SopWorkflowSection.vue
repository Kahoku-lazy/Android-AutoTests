<script setup lang="ts">
import { computed, onMounted, ref } from "vue"
import { ElMessage } from "element-plus"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import FormDialog from "@/shared/components/patterns/FormDialog.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import SkeletonCard from "@/shared/components/patterns/SkeletonCard.vue"
import { formatApiError } from "@/shared/api-client"
import { useAuthUser } from "@/shared/composables/useAuthUser"
import { listSopWorkflows, publishWorkflow } from "../api/assistants"
import { workflowCards } from "../helpers/sop-card"
import AssistantCardView from "./AssistantCard.vue"
import SectionBar from "./SectionBar.vue"
import SopWorkflowEditor from "./SopWorkflowEditor.vue"
import type { AssistantCard, SopWorkflow, SopWorkflowCard } from "../types"

const { isAssistantAuthor } = useAuthUser()

const props = defineProps<{ cards: AssistantCard[] }>()
const emit = defineEmits<{ loaded: [workflows: SopWorkflow[]] }>()

const workflows = ref<SopWorkflow[]>([])
const loading = ref(false)
const loaded = ref(false)
const error = ref("")
const editorOpen = ref(false)
const editing = ref<SopWorkflow | null>(null)
const publishError = ref<Record<string, string>>({})

interface SopEditorHandle {
  save: () => Promise<void>
  remove: () => Promise<void>
  saving: boolean
  deleting: boolean
  noCards: boolean
}

const editorRef = ref<SopEditorHandle | null>(null)

const tiles = computed<SopWorkflowCard[]>(() => workflowCards(workflows.value, props.cards))

async function load(): Promise<void> {
  loading.value = true
  error.value = ""
  try {
    workflows.value = await listSopWorkflows()
    loaded.value = true
    emit("loaded", workflows.value)
  } catch (e) {
    error.value = formatApiError(e as never, "工作流加载失败")
  } finally {
    loading.value = false
  }
}

function openCreate(): void {
  editing.value = null
  editorOpen.value = true
}

function openEdit(tile: SopWorkflowCard): void {
  editing.value = workflows.value.find((item) => item.id === tile.id) || null
  editorOpen.value = true
}

function closeEditor(): void {
  editorOpen.value = false
  editing.value = null
}

async function onChanged(): Promise<void> {
  closeEditor()
  await load()
}

async function publish(tile: SopWorkflowCard): Promise<void> {
  const key = String(tile.id)
  publishError.value = { ...publishError.value, [key]: "" }
  try {
    await publishWorkflow(tile.id)
    workflows.value = workflows.value.map((item) =>
      item.id === tile.id ? { ...item, release_state: "published" } : item,
    )
    ElMessage.success("已发布")
  } catch (cause) {
    const message = formatApiError(cause as never, "发布失败")
    publishError.value = { ...publishError.value, [key]: message }
    ElMessage.error(message)
  }
}

onMounted(load)
</script>

<template>
  <section class="sop-section" aria-label="工作流">
    <SectionBar title="工作流" :count="`共 ${workflows.length} 条`">
      <template #action>
        <DoodleBtn v-if="isAssistantAuthor" tone="yellow" @click="openCreate">新建工作流</DoodleBtn>
      </template>
    </SectionBar>

    <ErrorState v-if="error" :message="error" @retry="load" />
    <SkeletonCard v-else-if="loading && !loaded" variant="list" :lines="3" />
    <template v-else>
      <EmptyState
        v-if="!tiles.length"
        icon="🧩"
        text="还没有工作流"
        hint="新建一条，卡片上只放名称与两个助手"
      />
      <div v-else class="sop-section__grid">
        <AssistantCardView
          v-for="(tile, index) in tiles"
          :key="tile.id"
          :item="{ kind: 'workflow', card: tile }"
          :can-edit="isAssistantAuthor"
          :can-publish="isAssistantAuthor"
          :error="publishError[String(tile.id)] || ''"
          :index="index"
          @edit="openEdit(tile)"
          @publish="publish(tile)"
        />
      </div>
    </template>

    <FormDialog
      v-model="editorOpen"
      :title="editing ? '配置工作流' : '新建工作流'"
      :submit-text="editing ? '保存' : '创建'"
      :submitting="editorRef?.saving"
      :submit-disabled="editorRef?.saving || editorRef?.noCards"
      @submit="editorRef?.save()"
      @cancel="closeEditor"
    >
      <SopWorkflowEditor
        ref="editorRef"
        :workflow="editing"
        :cards="cards"
        @close="closeEditor"
        @saved="onChanged"
        @deleted="onChanged"
      />
      <template #footer>
        <div class="sop-editor-actions">
          <DoodleBtn
            v-if="editing"
            tone="danger"
            :disabled="editorRef?.deleting"
            @click="editorRef?.remove()"
          >
            删除
          </DoodleBtn>
          <span class="sop-editor-actions__spacer" />
          <DoodleBtn tone="paper" @click="closeEditor">取消</DoodleBtn>
          <DoodleBtn
            tone="yellow"
            :disabled="editorRef?.saving || editorRef?.noCards"
            @click="editorRef?.save()"
          >
            {{ editing ? "保存" : "创建" }}
          </DoodleBtn>
        </div>
      </template>
    </FormDialog>
  </section>
</template>

<style scoped>
.sop-editor-actions {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  width: 100%;
}

.sop-editor-actions__spacer {
  flex: 1;
}

.sop-section {
  display: grid;
  gap: var(--app-space-md);
}

.sop-section__grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, 280px);
  gap: var(--app-space-lg);
  align-items: start;
}
</style>
