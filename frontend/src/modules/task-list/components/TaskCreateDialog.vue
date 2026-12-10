<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue"
import { useRouter } from "vue-router"
import { ElMessage } from "element-plus"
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
const material = ref<File | null>(null)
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
  material.value = null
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
  selectedCaseIds.value = []
  serial.value = ""
  error.value = ""
})

onMounted(() => {
  resetForm()
  void load()
})

function onMaterial(event: Event): void {
  material.value = (event.target as HTMLInputElement).files?.[0] || null
  error.value = ""
}

function close(): void {
  emit("close")
}

defineExpose({ run, close, running, canRun })

function goAssistant(): void {
  close()
  void router.push("/ai-assistant")
}

async function run(): Promise<void> {
  if (!canRun.value || !selectedWorkflow.value) return
  running.value = true
  error.value = ""
  try {
    const created = await runSopWorkflow({
      workflowId: selectedWorkflow.value.id,
      title: selectedWorkflow.value.name,
      caseIds: selectedCaseIds.value,
      serial: serial.value.trim(),
      material: isUi.value ? null : material.value,
    })
    const createdCount = created.task_ids?.length || 1
    if (createdCount > 1) {
      ElMessage.success(`已创建 ${createdCount} 个任务，按勾选顺序排队执行`)
    }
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
      <div class="task-create__row" :class="{ 'is-single': !isUi }">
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

        <label v-if="isUi" class="task-create__field">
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
      </div>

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
            <div class="task-create__summary">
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
                每条勾选的用例各自成一个任务，按勾选顺序在同一设备上排队执行。
              </p>
            </div>
          </aside>

          <section class="task-create__main">
            <CasePicker
              :projects="projects"
              :model-value="selectedCaseIds"
              :loading="casesLoading"
              :error="casesError"
              @update:model-value="selectedCaseIds = $event"
              @retry="loadCases"
            />
          </section>
        </div>
      </template>

      <p v-if="error" class="task-create__error">{{ error }}</p>

      <div class="task-create__actions">
        <p class="task-create__status" :class="{ 'is-blocked': !canRun }">
          <template v-if="!selectedWorkflow">先选择一条已发布工作流</template>
          <template v-else-if="devicesError && isUi"> {{ devicesError }}，暂时不能提交 </template>
          <template v-else-if="blockReason">{{ blockReason }}</template>
          <template v-else-if="isUi">
            已选 <b>{{ selectedCaseIds.length }}</b> 条用例 · 可以开始
          </template>
          <template v-else>材料已就绪 · 可以开始</template>
        </p>
      </div>
    </template>
  </div>
</template>

<style src="./TaskCreateDialog.style.css" scoped></style>
