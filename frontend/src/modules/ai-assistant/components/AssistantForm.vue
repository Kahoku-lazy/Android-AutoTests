<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from "vue"
import { ElMessage } from "element-plus"
import { confirmDecision } from "@/shared/components/patterns/confirm"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import ControlSeg from "@/shared/components/controls/ControlSeg.vue"
import ControlSelect from "@/shared/components/controls/ControlSelect.vue"
import AssistantSkillsPicker from "./AssistantSkillsPicker.vue"
import { formatApiError } from "@/shared/api-client"
import {
  avatarUrl,
  createAssistant,
  deleteAssistant,
  listAgentModelOptions,
  listSkillCatalog,
  listToolCatalog,
  updateAssistant,
} from "../api/assistants"
import {
  blankForm,
  formFromCard,
  toSkillSelection,
  toToolSelection,
  type EditorForm,
} from "../helpers/editor-form"
import { assistantInUseMessage, workflowsUsingAssistant } from "../helpers/assistant-usage"
import { markerVars } from "../helpers/marker"
import type {
  AgentModelCredentialOption,
  AgentKind,
  AssistantCard,
  SkillCatalogItem,
  SopWorkflow,
  ToolCatalogDomain,
} from "../types"
import "../editor-form.css"

const AGENT_KIND_OPTIONS: { value: AgentKind; label: string }[] = [
  { value: "executor", label: "执行者" },
  { value: "verifier", label: "验收者" },
  { value: "planner", label: "规划者" },
]

const PRESET_OPTIONS: { value: "all" | "readonly"; label: string }[] = [
  { value: "all", label: "全部" },
  { value: "readonly", label: "只读" },
]

const props = defineProps<{ card?: AssistantCard | null; workflows?: SopWorkflow[] }>()
const emit = defineEmits<{ saved: []; deleted: [] }>()

const form = ref<EditorForm>(props.card ? formFromCard(props.card) : blankForm())
const agentCredentials = ref<AgentModelCredentialOption[]>([])
const catalog = ref<ToolCatalogDomain[]>([])
const skillCatalog = ref<SkillCatalogItem[]>([])
const catalogLoaded = ref(false)
const avatar = ref<File | null>(null)
const avatarFile = ref<HTMLInputElement>()
const promptFile = ref<HTMLInputElement>()
const clearAvatar = ref(false)
const existingAvatar = ref("")
const pickedUrl = ref("")
const saving = ref(false)
const deleting = ref(false)
const error = ref("")
const promptBig = ref(false)

const editing = computed(() => Boolean(props.card))
const previewUrl = computed(
  () => pickedUrl.value || (clearAvatar.value ? "" : existingAvatar.value),
)
const swatchVars = computed(() => markerVars(props.card?.marker || "teal"))

const avatarHint = computed(() =>
  editing.value ? "不上传就显示该助手的笔色渐变圆" : "不上传就显示创建时分配的笔色渐变圆",
)

const agentModelOptions = computed(() =>
  agentCredentials.value.flatMap((credential) =>
    credential.models.map((model) => ({
      value: model.id,
      label: `${credential.name} / ${model.model_id}（${model.model_class}）`,
    })),
  ),
)

const selectedAgentBinding = computed(() => {
  for (const credential of agentCredentials.value) {
    const model = credential.models.find((item) => item.id === form.value.credentialModelId)
    if (model) return { credential, model }
  }
  return null
})

const domainOptions = computed(() => [
  { value: "", label: "不挂工具" },
  ...catalog.value.map((item) => ({ value: item.domain, label: item.label })),
])

const previewModelLabel = computed(() => {
  const binding = selectedAgentBinding.value
  if (binding) return `${binding.credential.name} / ${binding.model.model_id}`
  return props.card?.model_name || "未选择模型"
})

const promptLines = computed(() =>
  form.value.systemPrompt ? form.value.systemPrompt.split("\n").length : 0,
)
const promptChars = computed(() => form.value.systemPrompt.replace(/\s/g, "").length)

const formSnapshot = computed(() =>
  JSON.stringify({
    form: form.value,
    avatar: avatar.value
      ? `${avatar.value.name}:${avatar.value.size}:${avatar.value.lastModified}`
      : "",
    clearAvatar: clearAvatar.value,
  }),
)
const baseline = ref(formSnapshot.value)
const dirty = computed(() => baseline.value !== formSnapshot.value)

defineExpose({
  save,
  remove,
  saving,
  deleting,
  dirty,
  form,
  avatarPreview: previewUrl,
  previewModelLabel,
})

function markClean(): void {
  baseline.value = formSnapshot.value
}

function onKindChange(value: string | number): void {
  form.value.agentKind = String(value) as AgentKind
}

function onPresetChange(value: string | number): void {
  form.value.preset = String(value) === "all" ? "all" : "readonly"
}

function onAgentModelChange(value: string | number | null): void {
  const next = value == null || value === "" ? null : Number(value)
  form.value.credentialModelId = next
}

function onDomainChange(value: string | number | null): void {
  form.value.domain = value == null ? "" : String(value)
}

onMounted(async () => {
  try {
    const [agentOptions, toolCatalog, skills] = await Promise.all([
      listAgentModelOptions(),
      listToolCatalog(),
      listSkillCatalog(),
    ])
    agentCredentials.value = agentOptions
    catalog.value = toolCatalog
    skillCatalog.value = skills
    catalogLoaded.value = true
    if (props.card?.has_avatar && !clearAvatar.value) {
      existingAvatar.value = await avatarUrl(props.card.assistant_id)
    }
  } catch (e) {
    error.value = formatApiError(e as never, "配置项加载失败")
  } finally {
    catalogLoaded.value = true
  }
})

onUnmounted(() => {
  if (pickedUrl.value) URL.revokeObjectURL(pickedUrl.value)
})

function onFile(event: Event): void {
  const file = (event.target as HTMLInputElement).files?.[0] || null
  if (pickedUrl.value) URL.revokeObjectURL(pickedUrl.value)
  avatar.value = file
  clearAvatar.value = false
  pickedUrl.value = file ? URL.createObjectURL(file) : ""
}

function removeAvatar(): void {
  if (pickedUrl.value) URL.revokeObjectURL(pickedUrl.value)
  pickedUrl.value = ""
  avatar.value = null
  clearAvatar.value = true
  existingAvatar.value = ""
}

function readPromptFile(event: Event): void {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ""
  if (!file) return
  if (!file.name.toLowerCase().endsWith(".md")) {
    ElMessage.warning("请上传 .md 文件")
    return
  }
  const reader = new FileReader()
  reader.onload = () => {
    form.value.systemPrompt = String(reader.result || "")
    ElMessage.success("已读入，可继续修改")
  }
  reader.onerror = () => {
    ElMessage.error("文件读取失败")
  }
  reader.readAsText(file)
}

async function remove(): Promise<void> {
  if (!props.card) return
  const usedBy = workflowsUsingAssistant(props.card.assistant_id, props.workflows || [])
  if (usedBy.length) {
    error.value = assistantInUseMessage(usedBy)
    ElMessage.warning(error.value)
    return
  }
  const confirmed = await confirmDecision({
    title: "删除助手",
    message: `删除「${props.card.display_name}」？名片从列表消失，已有的对话记录与历史任务不受影响。`,
    severity: "danger",
    confirmText: "删除",
  })
  if (!confirmed) return
  deleting.value = true
  try {
    await deleteAssistant(props.card.assistant_id)
    ElMessage.success("助手已删除")
    markClean()
    emit("deleted")
  } catch (e) {
    error.value = formatApiError(e as never, "删除失败")
  } finally {
    deleting.value = false
  }
}

async function save(): Promise<void> {
  error.value = ""
  const displayName = form.value.displayName.trim()
  if (!displayName) {
    error.value = "给助手起个名字"
    return
  }
  if (!form.value.agentKind) {
    error.value = "请选择 Agent 类型"
    return
  }
  if (form.value.credentialModelId == null) {
    error.value = "请选择模型"
    return
  }
  if (!form.value.supportsText && !form.value.supportsImage) {
    error.value = "请至少选择文本或图片之一"
    return
  }
  let parsed: unknown
  try {
    parsed = JSON.parse(form.value.modelParameters.trim() || "{}")
  } catch {
    error.value = "运行参数必须是合法的 JSON 对象"
    return
  }
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
    error.value = "运行参数必须是 JSON 对象"
    return
  }
  saving.value = true
  const base = {
    display_name: displayName,
    credential_model_id: form.value.credentialModelId,
    model_parameters: parsed as Record<string, unknown>,
    supports_text: form.value.supportsText,
    supports_image: form.value.supportsImage,
    system_prompt: form.value.systemPrompt,
    agent_kind: form.value.agentKind,
    tools: toToolSelection(form.value),
    skills: toSkillSelection(form.value),
  }
  try {
    let saved
    if (props.card) {
      saved = await updateAssistant(props.card.assistant_id, {
        ...base,
        revision: props.card.revision,
        avatar: avatar.value,
        clearAvatar: clearAvatar.value,
      })
    } else {
      saved = await createAssistant({ ...base, avatar: avatar.value })
    }
    markClean()
    ElMessage.success(
      saved?.release_state === "published"
        ? "助手已保存"
        : "助手已保存，请发布后生效",
    )
    emit("saved")
  } catch (e) {
    const raw = e as { message?: string }
    error.value = raw.message || formatApiError(e as never, "保存失败")
    ElMessage.error(error.value)
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <div class="assistant-form">
    <section id="assistant-sec-info" class="doc-section assistant-form__section">
      <header class="assistant-form__head">
        <h3 class="doc-section__title">助手信息</h3>
        <span class="assistant-form__hint">名片上展示的信息</span>
      </header>

      <div class="assistant-avatar">
        <img v-if="previewUrl" class="assistant-avatar__img" :src="previewUrl" alt="" />
        <span v-else class="assistant-avatar__dot" :style="swatchVars" aria-hidden="true" />
        <div class="assistant-avatar__side">
          <div class="assistant-avatar__row">
            <input
              ref="avatarFile"
              class="assistant-form__file"
              type="file"
              accept="image/*"
              @change="onFile"
            />
            <DoodleBtn tone="paper" @click="avatarFile?.click()">
              {{ previewUrl ? "换一张" : "选择图片" }}
            </DoodleBtn>
            <DoodleBtn v-if="previewUrl" tone="paper" @click="removeAvatar">移除</DoodleBtn>
          </div>
          <p class="assistant-avatar__hint">{{ avatarHint }}</p>
        </div>
      </div>

      <div class="assistant-form__grid">
        <label class="assistant-field">
          <span class="assistant-field__label">名称</span>
          <input
            v-model="form.displayName"
            class="assistant-input"
            placeholder="给这位助手起个名字"
          />
        </label>
        <div class="assistant-field">
          <span class="assistant-field__label">Agent 类型</span>
          <ControlSeg
            :model-value="form.agentKind"
            :items="AGENT_KIND_OPTIONS"
            aria-label="Agent 类型"
            @update:model-value="onKindChange"
          />
        </div>
      </div>
    </section>

    <section id="assistant-sec-model" class="doc-section assistant-form__section">
      <header class="assistant-form__head">
        <h3 class="doc-section__title">模型与参数</h3>
        <span class="assistant-form__hint">模型已绑定所属凭证，选择模型即可关联凭证信息</span>
      </header>

        <div class="assistant-field">
          <span class="assistant-field__label">模型名称</span>
          <ControlSelect
            :model-value="form.credentialModelId"
            :options="agentModelOptions"
            placeholder="请选择模型"
            width="full"
            @update:model-value="onAgentModelChange"
          />
        </div>
        <div v-if="selectedAgentBinding" class="assistant-model-binding">
          <span>所属凭证：{{ selectedAgentBinding.credential.name }}</span>
          <span>API 协议：{{ selectedAgentBinding.credential.api_protocol }}</span>
          <span>API 地址：{{ selectedAgentBinding.credential.base_url }}</span>
          <span>模型实现：{{ selectedAgentBinding.model.model_class }}</span>
        </div>
        <div class="assistant-field">
          <span class="assistant-field__label">助手输入能力</span>
          <div class="assistant-modalities">
            <label class="assistant-modality">
              <input
                v-model="form.supportsText"
                type="checkbox"
                :disabled="form.credentialModelId == null"
              />
              <span>支持文本</span>
            </label>
            <label class="assistant-modality">
              <input
                v-model="form.supportsImage"
                type="checkbox"
                :disabled="form.credentialModelId == null"
              />
              <span>支持图片</span>
            </label>
          </div>
          <span class="assistant-avatar__hint">
            由该助手自行决定 AgentScope 中是否可读取文本或图片，至少选择一项
          </span>
        </div>
        <label class="assistant-field">
          <span class="assistant-field__label">运行参数（JSON，可选）</span>
          <textarea
            v-model="form.modelParameters"
            class="assistant-input assistant-model-params"
            rows="2"
            spellcheck="false"
          />
          <span class="assistant-avatar__hint">
            仅覆盖所选模型的 AgentScope Parameters；留空使用默认值
          </span>
        </label>
        <p
          v-if="catalogLoaded && !agentCredentials.length"
          class="assistant-form__note"
        >
          暂无可用新模型，请先在模型配置页配置凭证、加载模型并填写 chat 分类标签。
        </p>
    </section>

    <section id="assistant-sec-prompt" class="doc-section assistant-form__section">
      <header class="assistant-form__head">
        <h3 class="doc-section__title">系统提示词</h3>
        <div class="assistant-form__tools">
          <DoodleBtn tone="paper" @click="promptFile?.click()">上传 Markdown</DoodleBtn>
          <input
            ref="promptFile"
            class="assistant-form__file"
            type="file"
            accept=".md,text/markdown"
            @change="readPromptFile"
          />
          <DoodleBtn tone="paper" @click="promptBig = !promptBig">
            {{ promptBig ? "收起" : "放大编辑" }}
          </DoodleBtn>
        </div>
      </header>
      <textarea
        v-model="form.systemPrompt"
        class="assistant-input assistant-textarea"
        :class="{ 'assistant-textarea--big': promptBig }"
        rows="12"
        placeholder="可留空，或上传 .md 后继续修改"
      />
      <p class="assistant-prompt__foot">
        <span>支持 Markdown；上传 .md 会替换当前内容，可继续修改</span>
        <span>{{ promptLines }} 行 · {{ promptChars }} 字</span>
      </p>
    </section>

    <section id="assistant-sec-tools" class="doc-section assistant-form__section">
      <header class="assistant-form__head">
        <h3 class="doc-section__title">工具与技能</h3>
        <span class="assistant-form__hint">先选基础工具域，再按需勾技能</span>
      </header>

      <div class="assistant-form__toolgrid">
        <div class="assistant-field">
          <span class="assistant-field__label">基础工具域</span>
          <ControlSelect
            :model-value="form.domain"
            :options="domainOptions"
            width="full"
            @update:model-value="onDomainChange"
          />
        </div>
        <div v-if="form.domain" class="assistant-field">
          <span class="assistant-field__label">预设</span>
          <ControlSeg
            :model-value="form.preset"
            :items="PRESET_OPTIONS"
            aria-label="工具预设"
            @update:model-value="onPresetChange"
          />
        </div>
      </div>

      <AssistantSkillsPicker v-model="form.skills" :catalog="skillCatalog" />
    </section>

    <p v-if="error" class="assistant-form__error" role="alert">{{ error }}</p>
  </div>
</template>
