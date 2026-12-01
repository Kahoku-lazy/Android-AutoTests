<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue"
import { useRouter } from "vue-router"
import CasePicker from "./CasePicker.vue"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import { formatApiError } from "@/shared/api-client"
import { listDevices } from "@/shared/api/devices"
import { deviceAddress, deviceLabel, isSelectableDevice } from "@/shared/helpers/device-address"
import { listAutomationProjects, listWorkflowOptions, runSopWorkflow } from "../api/tasks"
import { summarizePicked, type CaseProjectGroup } from "../helpers/case-picker"
import { taskCreateError } from "../helpers/task-create"
import type { WorkflowOption } from "@/shared/types/ai"
import type { DeviceRecord } from "@/shared/types/device"

const emit = defineEmits<{
  close: []
  submitted: [taskId: number]
}>()

const router = useRouter()
const workflows = ref<WorkflowOption[]>([])
const workflowId = ref<number | null>(null)
const source = ref<"yaml" | "platform">("platform")
const material = ref<File | null>(null)
const yaml = ref<File | null>(null)
const selectedCaseIds = ref<string[]>([])
const projects = ref<CaseProjectGroup[]>([])
const casesLoading = ref(false)
const casesError = ref("")
const serial = ref("")
const running = ref(false)
const error = ref("")
const devices = ref<DeviceRecord[]>([])
const devicesLoading = ref(false)
const devicesError = ref("")

const selectedWorkflow = computed(
  () => workflows.value.find((item) => item.id === workflowId.value) || null,
)
const kind = computed(() => selectedWorkflow.value?.kind || "")
const isUi = computed(() => kind.value === "ui_automation")
const deviceOptions = computed(() =>
  devices.value
    .filter(isSelectableDevice)
    .map((device) => ({ value: deviceAddress(device), label: deviceLabel(device) })),
)
const picked = computed(() => summarizePicked(selectedCaseIds.value, projects.value))
const blockReason = computed(() => {
  if (!workflows.value.length) return "还没有可执行的工作流"
  if (!selectedWorkflow.value) return "先选一条工作流"
  if (!isUi.value && !material.value) return "先上传文档"
  return (
    taskCreateError(
      {
        workflowId: workflowId.value,
        source: source.value,
        yamlName: yaml.value?.name || "",
        caseCount: selectedCaseIds.value.length,
        serial: serial.value,
      },
      kind.value,
    ) || ""
  )
})
const canRun = computed(
  () =>
    !blockReason.value &&
    !running.value &&
    (!isUi.value || !devicesError.value) &&
    Boolean(selectedWorkflow.value),
)

function resetForm(): void {
  workflowId.value = null
  source.value = "platform"
  material.value = null
  yaml.value = null
  selectedCaseIds.value = []
  serial.value = ""
  error.value = ""
}

async function loadWorkflows(): Promise<void> {
  try {
    workflows.value = await listWorkflowOptions()
    if (!workflows.value.some((item) => item.id === workflowId.value)) {
      workflowId.value = null
    }
  } catch (e) {
    error.value = formatApiError(e as never, "工作流加载失败")
  }
}

async function loadDevices(): Promise<void> {
  devicesLoading.value = true
  devicesError.value = ""
  try {
    devices.value = await listDevices()
  } catch (e) {
    devicesError.value = formatApiError(e as never, "设备列表加载失败")
  } finally {
    devicesLoading.value = false
  }
}

async function loadCases(): Promise<void> {
  casesLoading.value = true
  casesError.value = ""
  try {
    projects.value = await listAutomationProjects()
  } catch (e) {
    casesError.value = formatApiError(e as never, "自动化用例加载失败")
  } finally {
    casesLoading.value = false
  }
}

async function load(): Promise<void> {
  await Promise.all([loadWorkflows(), loadDevices(), loadCases()])
}

watch(workflowId, () => {
  material.value = null
  yaml.value = null
  selectedCaseIds.value = []
  serial.value = ""
  source.value = "platform"
  error.value = ""
})

onMounted(() => {
  resetForm()
  void load()
})

function switchSource(next: "yaml" | "platform"): void {
  if (source.value === next) return
  source.value = next
  selectedCaseIds.value = []
  yaml.value = null
  error.value = ""
}

function onFile(event: Event): void {
  yaml.value = (event.target as HTMLInputElement).files?.[0] || null
  error.value = ""
}

function onMaterial(event: Event): void {
  material.value = (event.target as HTMLInputElement).files?.[0] || null
  error.value = ""
}

function close(): void {
  emit("close")
}

function goAssistant(): void {
  close()
  void router.push("/ai-assistant")
}

async function run(): Promise<void> {
  if (!canRun.value || !selectedWorkflow.value) return
  if (isUi.value && source.value === "yaml" && !yaml.value) return
  running.value = true
  error.value = ""
  try {
    const created = await runSopWorkflow({
      workflowId: selectedWorkflow.value.id,
      title: selectedWorkflow.value.name,
      yaml: source.value === "yaml" ? yaml.value : null,
      caseIds: source.value === "platform" ? selectedCaseIds.value : [],
      serial: serial.value.trim(),
      material: isUi.value ? null : material.value,
    })
    emit("submitted", created.id)
    close()
  } catch (e) {
    error.value = formatApiError(e as never, "提交失败")
  } finally {
    running.value = false
  }
}
</script>

<template>
  <div class="task-create">
    <div v-if="!workflows.length" class="task-create__empty">
      <p v-if="error" class="task-create__error">{{ error }}</p>
      <p>还没有可执行的工作流。</p>
      <p class="task-create__hint">先在平台助手创建并发布工作流，再回到这里创建任务。</p>
      <DoodleBtn tone="paper" @click="goAssistant">去平台助手</DoodleBtn>
    </div>

    <template v-else>
      <label class="task-create__field">
        <span class="task-create__label">工作流</span>
        <select v-model.number="workflowId" class="task-create__input">
          <option :value="null">请选择已发布工作流</option>
          <option v-for="item in workflows" :key="item.id" :value="item.id">
            {{ item.name }}
          </option>
        </select>
        <span class="task-create__hint">只列已发布工作流</span>
      </label>

      <template v-if="selectedWorkflow">
        <label v-if="!isUi" class="task-create__field">
          <span class="task-create__label">{{
            kind === "case_authoring" ? "模块材料" : "需求文档"
          }}</span>
          <input
            class="task-create__input"
            type="file"
            accept=".pdf,.doc,.docx,.md,.markdown,.yaml,.yml"
            @change="onMaterial"
          />
          <span class="task-create__hint">
            支持 PDF、Word、Markdown、YAML，提交后统一解析成 Markdown
          </span>
        </label>

        <div v-else class="task-create__grid">
          <aside class="task-create__side">
            <div class="task-create__field">
              <span id="task-source-label" class="task-create__label">用例来源</span>
              <div class="task-create__seg" role="group" aria-labelledby="task-source-label">
                <button
                  type="button"
                  class="task-create__seg-btn"
                  :class="{ 'is-on': source === 'platform' }"
                  :aria-pressed="source === 'platform'"
                  @click="switchSource('platform')"
                >
                  平台用例
                </button>
                <button
                  type="button"
                  class="task-create__seg-btn"
                  :class="{ 'is-on': source === 'yaml' }"
                  :aria-pressed="source === 'yaml'"
                  @click="switchSource('yaml')"
                >
                  本地 YAML
                </button>
              </div>
            </div>

            <label class="task-create__field">
              <span class="task-create__label">设备</span>
              <select
                v-model="serial"
                class="task-create__input"
                :disabled="devicesLoading || Boolean(devicesError)"
              >
                <option value="">请选择设备</option>
                <option v-for="item in deviceOptions" :key="item.value" :value="item.value">
                  {{ item.label }}
                </option>
              </select>
              <span v-if="devicesError" class="task-create__hint">
                {{ devicesError }}，暂时不能提交
              </span>
              <span v-else-if="devicesLoading" class="task-create__hint"> 设备列表加载中… </span>
              <span v-else-if="!deviceOptions.length" class="task-create__hint">
                设备管理里还没有可连设备，暂时不能提交
              </span>
              <span v-else class="task-create__hint"> 只列设备管理里可连的设备，不手填序列号 </span>
            </label>

            <div v-if="source === 'platform'" class="task-create__summary">
              <p class="task-create__summary-k">本次选用例</p>
              <p class="task-create__summary-v">
                <b>{{ picked.count }}</b> 条 · 覆盖 <b>{{ picked.projectCount }}</b> 个项目
              </p>
              <p v-if="picked.names.length" class="task-create__summary-list">
                <span v-for="name in picked.names" :key="name" class="task-create__summary-item"
                  >· {{ name }}</span
                >
                <span v-if="picked.rest" class="task-create__summary-item">
                  … 还有 {{ picked.rest }} 条
                </span>
              </p>
              <p v-else class="task-create__summary-list">还没有勾选用例</p>
              <p class="task-create__summary-note">
                所选用例按步骤编译成一份里程碑，作为任务配置随任务提交。
              </p>
            </div>
          </aside>

          <section class="task-create__main">
            <CasePicker
              v-if="source === 'platform'"
              :projects="projects"
              :model-value="selectedCaseIds"
              :loading="casesLoading"
              :error="casesError"
              @update:model-value="selectedCaseIds = $event"
              @retry="loadCases"
            />

            <div v-else class="task-create__yaml">
              <div class="task-create__yaml-head">
                <span class="task-create__label">里程碑 YAML</span>
                <span class="task-create__hint">上传后按里程碑执行，不选平台用例</span>
              </div>
              <div class="task-create__pick-row">
                <label class="task-create__pick">
                  <input
                    class="task-create__file"
                    type="file"
                    accept=".yaml,.yml"
                    @change="onFile"
                  />
                  <span>选择文件</span>
                </label>
                <span class="task-create__filename">
                  {{ yaml?.name || "未选择任何文件" }}
                </span>
              </div>
              <p class="task-create__hint">
                一份里程碑 YAML，顶层含 name 与 steps；提交时作为任务配置上传。
              </p>
            </div>
          </section>
        </div>
      </template>

      <p v-if="error" class="task-create__error">{{ error }}</p>

      <div class="task-create__actions">
        <p class="task-create__status" :class="{ 'is-blocked': !canRun }">
          <template v-if="!selectedWorkflow">先选择一条已发布工作流</template>
          <template v-else-if="devicesError && isUi"> {{ devicesError }}，暂时不能提交 </template>
          <template v-else-if="blockReason">{{ blockReason }}</template>
          <template v-else-if="isUi && source === 'platform'">
            已选 <b>{{ selectedCaseIds.length }}</b> 条用例 · 可以开始
          </template>
          <template v-else-if="isUi">里程碑已就绪 · 可以开始</template>
          <template v-else>材料已就绪 · 可以开始</template>
        </p>
        <div class="task-create__btns">
          <DoodleBtn tone="paper" @click="close">取消</DoodleBtn>
          <DoodleBtn tone="teal" :disabled="!canRun" @click="run">开始运行</DoodleBtn>
        </div>
      </div>
    </template>
  </div>
</template>

<style src="./TaskCreateDialog.style.css" scoped></style>
