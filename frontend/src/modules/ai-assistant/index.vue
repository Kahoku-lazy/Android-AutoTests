<script setup lang="ts">
import { computed, onMounted, ref } from "vue"
import { ElMessage } from "element-plus"
import { useRoute, useRouter } from "vue-router"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import SkeletonCard from "@/shared/components/patterns/SkeletonCard.vue"
import { formatApiError } from "@/shared/api-client"
import SectionDivider from "@/shared/components/SectionDivider.vue"
import AssistantCardView from "./components/AssistantCard.vue"
import SessionWorkbench from "./components/SessionWorkbench.vue"
import SectionBar from "./components/SectionBar.vue"
import SopWorkflowSection from "./components/SopWorkflowSection.vue"
import AssistantEditor from "./components/AssistantEditor.vue"
import FormDialog from "@/shared/components/patterns/FormDialog.vue"
import { useAuthUser } from "@/shared/composables/useAuthUser"
import { listAssistants, publishAssistant } from "./api/assistants"
import type { AssistantCard, SopWorkflow } from "./types"
import "./editor-form.css"

const route = useRoute()
const router = useRouter()
const { isAssistantAuthor } = useAuthUser()
const cards = ref<AssistantCard[]>([])
const loading = ref(false)
const loaded = ref(false)
const error = ref("")
const editorOpen = ref(false)
const editing = ref<AssistantCard | null>(null)

interface AssistantEditorHandle {
  save: () => Promise<void>
  remove: () => Promise<void>
  saving: boolean
  deleting: boolean
}

const editorRef = ref<AssistantEditorHandle | null>(null)
const workflows = ref<SopWorkflow[]>([])
const publishError = ref<Record<string, string>>({})

const mode = computed<"chat" | "config">(() => (route.query.mode === "config" ? "config" : "chat"))
const canAuthor = computed(() => isAssistantAuthor.value)

function setMode(next: "chat" | "config"): void {
  if (mode.value === next) return
  const query = { ...route.query }
  if (next === "config") query.mode = "config"
  else delete query.mode
  void router.replace({ query })
}

async function load(): Promise<void> {
  loading.value = true
  error.value = ""
  try {
    cards.value = await listAssistants()
    loaded.value = true
  } catch (e) {
    error.value = formatApiError(e as never, "助手加载失败")
  } finally {
    loading.value = false
  }
}

function openCreate(): void {
  editing.value = null
  editorOpen.value = true
}

function openEdit(card: AssistantCard): void {
  editing.value = card
  editorOpen.value = true
}

function closeEditor(): void {
  editorOpen.value = false
  editing.value = null
}

async function onSaved(): Promise<void> {
  closeEditor()
  await load()
}

async function publish(card: AssistantCard): Promise<void> {
  publishError.value = { ...publishError.value, [card.assistant_id]: "" }
  try {
    await publishAssistant(card.assistant_id)
    cards.value = cards.value.map((item) =>
      item.assistant_id === card.assistant_id ? { ...item, release_state: "published" } : item,
    )
    ElMessage.success("已发布")
  } catch (cause) {
    const message = formatApiError(cause as never, "发布失败")
    publishError.value = { ...publishError.value, [card.assistant_id]: message }
    ElMessage.error(message)
  }
}

onMounted(load)
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell ai-assistant-page ai-shell">
    <WorkbenchHeader
      title="平台助手"
      icon="bot"
      icon-gradient="linear-gradient(135deg, var(--c-ai), var(--assistant-marker-teal))"
    />
    <div class="doc-body">
      <div class="ai-shell__bar">
        <div class="ai-shell__modes">
          <DoodleBtn
            tone="paper"
            :class="{ 'is-active': mode === 'chat' }"
            @click="setMode('chat')"
          >
            聊天模式
          </DoodleBtn>
          <DoodleBtn
            tone="paper"
            :class="{ 'is-active': mode === 'config' }"
            @click="setMode('config')"
          >
            配置模式
          </DoodleBtn>
        </div>
        <span v-if="mode === 'config'" class="ai-shell__hint">管理助手与工作流</span>
      </div>

      <SessionWorkbench v-if="mode === 'chat'" :assistants="cards" />

      <template v-else>
        <SectionBar title="AI 助手" :count="`共 ${cards.length} 位助手`">
          <template #action>
            <DoodleBtn
              v-if="mode === 'config' && canAuthor"
              tone="teal"
              @click="router.push('/ai-assistant/evals')"
              >评测</DoodleBtn
            >
            <DoodleBtn v-if="mode === 'config' && canAuthor" tone="yellow" @click="openCreate"
              >新建助手</DoodleBtn
            >
          </template>
        </SectionBar>

        <ErrorState v-if="error" :message="error" @retry="load" />
        <SkeletonCard v-else-if="loading && !loaded" variant="card" :lines="3" />
        <template v-else>
          <EmptyState
            v-if="cards.length === 0"
            icon="🖍️"
            text="还没有助手"
            hint="新建一位，卡片上只放名称、头像、模型与类型"
          />
          <div v-if="cards.length > 0" class="ai-assistant-page__grid">
            <AssistantCardView
              v-for="(card, index) in cards"
              :key="card.assistant_id"
              :item="{ kind: 'assistant', card }"
              :index="index"
              :can-edit="canAuthor"
              :can-publish="canAuthor"
              :error="publishError[card.assistant_id] || ''"
              @edit="openEdit(card)"
              @publish="publish(card)"
            />
          </div>
          <SectionDivider class="ai-assistant-page__divider" />
          <SopWorkflowSection :cards="cards" @loaded="workflows = $event" />
        </template>
      </template>
    </div>

    <FormDialog
      v-model="editorOpen"
      :title="editing ? '编辑助手' : '新建助手'"
      :submit-text="editing ? '保存' : '创建'"
      :submitting="editorRef?.saving"
      @submit="editorRef?.save()"
      @cancel="closeEditor"
    >
      <AssistantEditor
        ref="editorRef"
        :card="editing"
        :workflows="workflows"
        @close="closeEditor"
        @saved="onSaved"
        @deleted="onSaved"
      />
      <template #footer>
        <div class="editor-actions">
          <DoodleBtn
            v-if="editing"
            tone="danger"
            :disabled="editorRef?.deleting"
            @click="editorRef?.remove()"
          >
            删除
          </DoodleBtn>
          <span class="editor-actions__spacer" />
          <DoodleBtn tone="paper" @click="closeEditor">取消</DoodleBtn>
          <DoodleBtn tone="yellow" :disabled="editorRef?.saving" @click="editorRef?.save()">
            {{ editing ? "保存" : "创建" }}
          </DoodleBtn>
        </div>
      </template>
    </FormDialog>
  </div>
</template>

<style scoped>
.editor-actions {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  width: 100%;
}

.editor-actions__spacer {
  flex: 1;
}

.ai-assistant-page.ai-shell {
  --paper: var(--color-white-100-s00-fill-ui);
  --app-bg-card: var(--color-white-100-s00-fill-ui);
  --app-bg-subtle: var(--color-white-100-s00-fill-ui);
}

.ai-shell__bar {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  flex-wrap: wrap;
  padding-bottom: var(--app-space-sm);
  border-bottom: var(--size-stroke-thin) solid var(--app-border-strong);
}

.ai-shell__modes {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
}

.ai-shell__modes :deep(.doodle-btn) {
  border-width: var(--size-stroke-base);
  border-radius: 2px;
  font-weight: var(--app-font-weight-regular);
  box-shadow: 2px 2px 0 0 var(--color-ink-34-s08-fill-ui);
}

.ai-shell__modes :deep(.doodle-btn:hover:not(:disabled):not(.is-disabled)) {
  box-shadow: 3px 3px 0 0 var(--color-ink-34-s08-fill-ui);
}

.ai-shell__modes :deep(.doodle-btn.is-active) {
  background: var(--c-case);
  border-color: var(--ink);
  box-shadow: 2px 2px 0 0 var(--color-ink-34-s08-fill-ui);
}

.ai-shell__modes :deep(.doodle-btn.is-active:hover) {
  box-shadow: 3px 3px 0 0 var(--color-ink-34-s08-fill-ui);
}

.ai-shell__hint {
  margin-left: auto;
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
}

.ai-assistant-page__grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: var(--app-space-lg);
  align-items: start;
}

.ai-assistant-page__divider {
  margin: var(--app-space-md) 0;
}
</style>
