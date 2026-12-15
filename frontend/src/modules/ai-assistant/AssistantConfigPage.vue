<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue"
import { onBeforeRouteLeave, useRoute, useRouter } from "vue-router"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import WorkbenchCrumbs from "@/shared/components/WorkbenchCrumbs.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import SkeletonCard from "@/shared/components/patterns/SkeletonCard.vue"
import { confirmDecision } from "@/shared/components/patterns/confirm"
import { useAuthUser } from "@/shared/composables/useAuthUser"
import { formatApiError } from "@/shared/api-client"
import AssistantForm from "./components/AssistantForm.vue"
import { listAssistants, listSopWorkflows } from "./api/assistants"
import { markerVars } from "./helpers/marker"
import type { EditorForm } from "./helpers/editor-form"
import type { AgentKind, AssistantCard, SopWorkflow } from "./types"

const CONFIG_MODE_PATH = "/ai-assistant?mode=config"

const KIND_LABELS: Record<AgentKind, string> = {
  executor: "执行者",
  verifier: "验收者",
  planner: "规划者",
}

const ANCHORS = [
  { id: "assistant-sec-identity", label: "身份" },
  { id: "assistant-sec-prompt", label: "系统提示词" },
  { id: "assistant-sec-tools", label: "工具与技能" },
]

interface AssistantFormHandle {
  save: () => Promise<void>
  remove: () => Promise<void>
  saving: boolean
  deleting: boolean
  dirty: boolean
  form: EditorForm
  avatarPreview: string
  previewModelLabel: string
}

const route = useRoute()
const router = useRouter()
const { isAssistantAuthor } = useAuthUser()

const isNew = computed(() => route.name === "ai-assistant-create")
const assistantId = computed(() => {
  const value = route.params.assistantId
  return Array.isArray(value) ? value[0] || "" : value || ""
})

const cards = ref<AssistantCard[]>([])
const workflows = ref<SopWorkflow[]>([])
const loading = ref(false)
const loaded = ref(false)
const error = ref("")
const editorRef = ref<AssistantFormHandle | null>(null)
const activeAnchor = ref(ANCHORS[0]?.id || "")

const canAuthor = computed(() => isAssistantAuthor.value)
const card = computed(() =>
  isNew.value ? null : cards.value.find((item) => item.assistant_id === assistantId.value) || null,
)
const formKey = computed(() => (isNew.value ? "new" : card.value?.assistant_id || "missing"))
const dirty = computed(() => editorRef.value?.dirty === true)

const crumbs = computed(() => {
  const current = isNew.value ? "新建助手" : card.value?.display_name || "编辑助手"
  return [
    { label: "平台助手", to: CONFIG_MODE_PATH },
    { label: "配置模式", to: CONFIG_MODE_PATH },
    { label: current },
  ]
})

const previewMarker = computed(() => card.value?.marker || "teal")
const previewAvatar = computed(() => editorRef.value?.avatarPreview || "")
const previewName = computed(() => {
  const typed = editorRef.value?.form?.displayName?.trim()
  if (typed) return typed
  if (isNew.value) return "未命名助手"
  return card.value?.display_name || "未命名助手"
})
const previewKind = computed(() => {
  const kind = editorRef.value?.form?.agentKind
  return kind ? KIND_LABELS[kind] : "未选择类型"
})
const previewModel = computed(() => {
  const fromForm = editorRef.value?.previewModelLabel
  if (fromForm) return fromForm
  if (isNew.value) return "未选择模型"
  return card.value?.model_name || "未选择模型"
})
const previewRole = computed(() => `${previewModel.value} · ${previewKind.value}`)
const previewState = computed<{ label: string; tone: "success" | "warning" | "neutral" }>(() => {
  if (isNew.value) return { label: "新建", tone: "neutral" }
  return card.value?.release_state === "published"
    ? { label: "已发布", tone: "success" }
    : { label: "草稿", tone: "warning" }
})

async function load(): Promise<void> {
  error.value = ""
  if (isNew.value) {
    cards.value = []
    workflows.value = []
    loading.value = false
    loaded.value = true
    return
  }
  loading.value = true
  loaded.value = false
  try {
    const [assistantList, workflowList] = await Promise.all([listAssistants(), listSopWorkflows()])
    cards.value = assistantList
    workflows.value = workflowList
    loaded.value = true
  } catch (e) {
    error.value = formatApiError(e as never, "助手加载失败")
  } finally {
    loading.value = false
  }
}

watch(
  [isNew, assistantId],
  () => {
    editorRef.value = null
    void load()
  },
  { immediate: true },
)

function goConfigMode(): void {
  void router.push({ path: "/ai-assistant", query: { mode: "config" } })
}

function onSaved(): void {
  goConfigMode()
}

function scrollToSection(id: string): void {
  activeAnchor.value = id
  document.getElementById(id)?.scrollIntoView({ block: "start" })
}

function handleBeforeUnload(event: BeforeUnloadEvent): void {
  if (!dirty.value) return
  event.preventDefault()
  event.returnValue = ""
}

onMounted(() => {
  window.addEventListener("beforeunload", handleBeforeUnload)
})

onBeforeUnmount(() => {
  window.removeEventListener("beforeunload", handleBeforeUnload)
})

onBeforeRouteLeave(async () => {
  if (!dirty.value) return true
  return await confirmDecision({
    title: "离开配置页？",
    message: "有未保存的修改，离开后这些修改会丢失。",
    severity: "danger",
    confirmText: "离开",
    cancelText: "留在本页",
  })
})
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell ai-assistant-page ai-shell assistant-config-page">
    <WorkbenchHeader
      title="平台助手"
      icon="bot"
      icon-gradient="linear-gradient(135deg, var(--c-ai), var(--assistant-marker-teal))"
    />
    <div class="doc-body">
      <WorkbenchCrumbs back-to="/ai-assistant?mode=config" back-label="返回配置" :items="crumbs" />

      <SkeletonCard v-if="loading" variant="list" :lines="6" />
      <ErrorState v-else-if="error" :message="error" @retry="load" />
      <EmptyState
        v-else-if="!isNew && !card"
        icon="🔍"
        text="找不到这位助手"
        hint="它可能已被删除，或当前账号看不到它"
      >
        <DoodleBtn tone="paper" @click="goConfigMode">回配置模式</DoodleBtn>
      </EmptyState>
      <template v-else-if="loaded">
        <div class="assistant-config__layout">
          <aside class="assistant-config__rail">
            <article
              class="assistant-config__card"
              :style="markerVars(previewMarker)"
              aria-label="名片预览"
            >
              <span class="assistant-config__pin" aria-hidden="true" />
              <img
                v-if="previewAvatar"
                class="assistant-config__avatar"
                :src="previewAvatar"
                alt=""
              />
              <span v-else class="assistant-config__swatch" aria-hidden="true" />
              <h2 class="assistant-config__name">{{ previewName }}</h2>
              <p class="assistant-config__role">{{ previewRole }}</p>
              <ControlChip
                class="assistant-config__state"
                variant="status"
                :tone="previewState.tone"
                :label="previewState.label"
              />
            </article>
            <nav class="assistant-config__anchors" aria-label="配置分区">
              <button
                v-for="item in ANCHORS"
                :key="item.id"
                type="button"
                class="assistant-config__anchor"
                :class="{ 'is-active': activeAnchor === item.id }"
                @click="scrollToSection(item.id)"
              >
                {{ item.label }}
              </button>
            </nav>
            <p class="assistant-config__note">
              配置保存后影响之后的运行；已发布版本不变，发布才生效。
            </p>
          </aside>

          <div class="assistant-config__main">
            <AssistantForm
              ref="editorRef"
              :key="formKey"
              :card="card"
              :workflows="workflows"
              @saved="onSaved"
              @deleted="onSaved"
            />
            <div class="assistant-config__actions">
              <DoodleBtn
                v-if="!isNew && canAuthor"
                tone="danger"
                :disabled="editorRef?.deleting"
                @click="editorRef?.remove()"
              >
                删除助手
              </DoodleBtn>
              <span v-if="dirty" class="assistant-config__dirty">有未保存的修改</span>
              <span class="assistant-config__spacer" />
              <DoodleBtn tone="paper" @click="goConfigMode">取消</DoodleBtn>
              <DoodleBtn
                v-if="canAuthor"
                tone="paper"
                :disabled="editorRef?.saving"
                @click="editorRef?.save()"
              >
                保存
              </DoodleBtn>
            </div>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<style scoped>
.assistant-config__layout {
  display: grid;
  grid-template-columns: var(--px-260) minmax(0, 1fr);
  gap: var(--app-space-lg);
  align-items: start;
}

.assistant-config__rail {
  position: sticky;
  top: 0;
  display: flex;
  flex-direction: column;
  gap: var(--app-space-md);
  min-width: 0;
}

.assistant-config__card {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--app-space-xs);
  padding: var(--app-space-lg) var(--app-space-md) var(--app-space-md);
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: var(--px-2);
  background: var(--app-bg-card);
  box-shadow: var(--px-3) var(--px-3) 0 0
    color-mix(in srgb, var(--assistant-marker) 32%, transparent);
  text-align: center;
}

.assistant-config__pin {
  position: absolute;
  top: calc(var(--px-6) * -1);
  left: 50%;
  width: var(--px-12);
  height: var(--px-12);
  border-radius: 50%;
  background: var(--assistant-marker);
  box-shadow: 0 0 0 var(--px-3) var(--app-bg-card);
  transform: translateX(-50%);
}

.assistant-config__avatar,
.assistant-config__swatch {
  flex: none;
  width: var(--px-72);
  height: var(--px-72);
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: 50%;
}

.assistant-config__avatar {
  object-fit: cover;
}

.assistant-config__swatch {
  background: linear-gradient(
    165deg,
    var(--assistant-marker) 0%,
    color-mix(in srgb, var(--assistant-marker) 34%, var(--app-bg-card)) 100%
  );
}

.assistant-config__name {
  margin: 0;
  max-width: 100%;
  overflow: hidden;
  color: var(--app-text-primary);
  font-size: var(--app-size-18);
  font-weight: var(--app-font-weight-bold);
  line-height: var(--app-line-height-tight);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.assistant-config__role {
  margin: 0;
  max-width: 100%;
  overflow: hidden;
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-snug);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.assistant-config__state {
  margin-top: var(--app-space-xs);
}

.assistant-config__anchors {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-xs);
  padding: var(--app-space-sm);
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: var(--px-2);
  background: var(--app-bg-card);
}

.assistant-config__anchor {
  display: flex;
  align-items: center;
  min-height: var(--px-30);
  padding: 0 var(--app-space-sm);
  border: var(--size-stroke-base) solid transparent;
  border-radius: var(--px-2);
  background: transparent;
  color: var(--app-text-primary);
  font-family: inherit;
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  line-height: var(--app-line-height-snug);
  text-align: left;
  cursor: pointer;
}

.assistant-config__anchor:hover {
  background: var(--app-highlight);
}

.assistant-config__anchor.is-active {
  border-color: var(--ink);
  background: var(--app-highlight);
}

.assistant-config__anchor:focus-visible {
  outline: var(--size-stroke-base) solid var(--comp-control-line-strong);
  outline-offset: var(--px-2);
}

.assistant-config__note {
  margin: 0;
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
  line-height: var(--app-line-height-normal);
}

.assistant-config__main {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-md);
  min-width: 0;
}

.assistant-config__actions {
  position: sticky;
  bottom: 0;
  z-index: var(--z-base);
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  flex-wrap: wrap;
  padding: var(--app-space-sm) var(--app-space-md);
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: var(--px-2);
  background: var(--app-bg-card);
}

.assistant-config__dirty {
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
  line-height: var(--app-line-height-snug);
}

.assistant-config__spacer {
  flex: 1;
}

@media (max-width: 1000px) {
  .assistant-config__layout {
    grid-template-columns: 1fr;
  }

  .assistant-config__rail {
    position: static;
  }
}
</style>
