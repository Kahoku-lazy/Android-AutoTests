<script setup lang="ts">
import { computed, onActivated, onMounted, ref } from "vue"
import { ElMessage } from "element-plus"
import { useRoute, useRouter } from "vue-router"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import FilterTabs from "@/shared/components/FilterTabs.vue"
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
import { useAuthUser } from "@/shared/composables/useAuthUser"
import { listAssistants, publishAssistant } from "./api/assistants"
import type { AssistantCard } from "./types"

const route = useRoute()
const router = useRouter()
const { isOperator } = useAuthUser()
const cards = ref<AssistantCard[]>([])
const loading = ref(false)
const loaded = ref(false)
const error = ref("")
const publishError = ref<Record<string, string>>({})

const mode = computed<"chat" | "config">(() => (route.query.mode === "config" ? "config" : "chat"))
const canManage = computed(() => isOperator.value)
const modeTabs = [
  { key: "chat", label: "聊天模式", panelId: "ai-panel-chat" },
  { key: "config", label: "配置模式", panelId: "ai-panel-config" },
]

function onModeChange(value: string): void {
  setMode(value === "config" ? "config" : "chat")
}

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
  void router.push("/ai-assistant/assistants/new")
}

function openEdit(card: AssistantCard): void {
  void router.push(`/ai-assistant/assistants/${encodeURIComponent(card.assistant_id)}`)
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

let activatedOnce = false

onMounted(() => {
  void load()
})

onActivated(() => {
  if (!activatedOnce) {
    activatedOnce = true
    return
  }
  void load()
})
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
          <FilterTabs
            :model-value="mode"
            :tabs="modeTabs"
            variant="boxed"
            semantics="tabs"
            accent="var(--c-ai)"
            @update:model-value="onModeChange"
          />
        </div>
        <span v-if="mode === 'config'" class="ai-shell__hint">管理助手与工作流</span>
      </div>

      <div
        :id="`ai-panel-${mode}`"
        role="tabpanel"
        :aria-label="modeTabs.find((tab) => tab.key === mode)?.label"
      >
        <SessionWorkbench v-if="mode === 'chat'" :assistants="cards" />

        <template v-else>
          <SectionBar title="AI 助手" :count="`共 ${cards.length} 位助手`">
            <template #action>
              <DoodleBtn v-if="mode === 'config' && canManage" tone="paper" @click="openCreate"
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
                :can-edit="canManage"
                :can-publish="canManage"
                :error="publishError[card.assistant_id] || ''"
                @edit="openEdit(card)"
                @publish="publish(card)"
              />
            </div>
            <SectionDivider class="ai-assistant-page__divider" />
            <SopWorkflowSection :cards="cards" />
          </template>
        </template>
      </div>
    </div>
  </div>
</template>

<style scoped>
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
