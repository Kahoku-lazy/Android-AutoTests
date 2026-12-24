<script setup lang="ts">
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import FilterTabs from "@/shared/components/FilterTabs.vue"
import FormDialog from "@/shared/components/patterns/FormDialog.vue"
import type { OpsModelConfig } from "../types"
import { useModelQuickDialog } from "../composables/useModelQuickDialog"
import ModelParamsPanel from "./ModelParamsPanel.vue"

const props = defineProps<{ modelValue: boolean; config?: OpsModelConfig | null }>()
const emit = defineEmits<{
  "update:modelValue": [value: boolean]
  "saved": []
}>()

const {
  open,
  isEdit,
  saving,
  save,
  KIND_TABS,
  selectedKind,
  onKindChange,
  KIND_LEAD,
  providerId,
  credentialType,
  credentialsLoading,
  onCredentialChange,
  currentCredentials,
  credentialLabel,
  baseUrl,
  apiKey,
  apiKeyRequired,
  discovering,
  discoverModels,
  modelHint,
  editModelName,
  candidates,
  isMulti,
  selectedNames,
  radioName,
  loaded,
  discoverNotice,
  dimensions,
  inputTypes,
  manualNames,
  removeManual,
  addManual,
  ADVANCED_HINT,
  catalogLoading,
  catalogNotice,
  parameterSchema,
  parameters,
  setParameters,
} = useModelQuickDialog(props, emit)
</script>

<template>
  <FormDialog
    v-model="open"
    :title="isEdit ? '编辑模型' : '新建模型'"
    :submit-text="isEdit ? '保存修改' : '创建模型'"
    size="wide"
    :submitting="saving"
    @submit="save"
  >
    <div class="sketch-kit model-quick">
      <FilterTabs
        v-if="!isEdit"
        :tabs="KIND_TABS"
        :model-value="selectedKind"
        variant="solid"
        semantics="tabs"
        @update:model-value="onKindChange"
      />
      <p v-else class="model-quick__lead">
        模型类型：{{ selectedKind === "embedding" ? "向量" : "聊天" }}（编辑时不可切换）
      </p>
      <p class="model-quick__lead">{{ KIND_LEAD[selectedKind] }}</p>

      <label class="sketch-field">
        <span class="sketch-field__label">厂商名称</span>
        <el-input
          v-model="providerId"
          placeholder="按 API 协议自动填入，可自定义厂商名称"
          autocomplete="off"
          spellcheck="false"
        />
      </label>

      <div class="model-quick__field-grid">
        <label class="sketch-field">
          <span class="sketch-field__label">API 协议</span>
          <el-select
            v-model="credentialType"
            :loading="credentialsLoading"
            @change="onCredentialChange"
          >
            <el-option
              v-for="item in currentCredentials"
              :key="item.type"
              :label="credentialLabel(item)"
              :value="item.type"
            />
          </el-select>
        </label>
        <label class="sketch-field">
          <span class="sketch-field__label">API 地址</span>
          <el-input
            v-model="baseUrl"
            placeholder="https://gateway.example/v1"
            autocomplete="off"
            spellcheck="false"
          />
        </label>
      </div>

      <label class="sketch-field">
        <span class="sketch-field__label">API 密钥</span>
        <el-input
          v-model="apiKey"
          type="password"
          show-password
          :placeholder="
            isEdit
              ? '留空表示不修改，输入则覆盖保存'
              : apiKeyRequired
                ? '输入 API 密钥'
                : '该协议无需 API 密钥（可留空）'
          "
          autocomplete="off"
        />
      </label>
      <p class="model-quick__hint">
        <template v-if="isEdit"> 只写不回显；留空表示不修改，填写后将重新加密保存。 </template>
        <template v-else> 只写不回显；保存时加密入库，编辑时留空表示不修改。 </template>
      </p>

      <div class="model-quick__divider" />

      <div class="model-quick__head">
        <span class="model-quick__title">模型</span>
        <DoodleBtn
          tone="paper"
          :loading="discovering"
          :disabled="discovering"
          @click="discoverModels"
        >
          {{ discovering ? "获取中…" : "获取可用模型" }}
        </DoodleBtn>
      </div>
      <p class="model-quick__hint">{{ modelHint }}</p>

      <label v-if="isEdit" class="sketch-field">
        <span class="sketch-field__label">模型名称</span>
        <el-input
          v-model="editModelName"
          placeholder="输入模型 ID"
          autocomplete="off"
          spellcheck="false"
        />
      </label>

      <div v-if="candidates.length" class="model-quick__results">
        <div class="model-quick__results-head">
          <span>{{ `已加载 ${candidates.length} 个候选模型` }}</span>
          <span>{{ isMulti ? "可多选" : "单选" }}</span>
        </div>
        <el-checkbox-group v-if="isMulti" v-model="selectedNames" class="model-quick__list">
          <div v-for="item in candidates" :key="item.name" class="model-quick__row">
            <el-checkbox :value="item.name">{{ item.name }}</el-checkbox>
          </div>
        </el-checkbox-group>
        <el-radio-group v-else v-model="radioName" class="model-quick__list">
          <div v-for="item in candidates" :key="item.name" class="model-quick__row">
            <el-radio :value="item.name">{{ item.name }}</el-radio>
          </div>
        </el-radio-group>
      </div>

      <p v-if="loaded && !candidates.length" class="model-quick__empty">
        {{ discoverNotice || "没有可显示的候选模型，可点「添加模型」手动填写模型 ID" }}
      </p>

      <div v-if="selectedKind === 'embedding'" class="model-quick__dimension">
        <label class="sketch-field">
          <span class="sketch-field__label">
            向量维度
            <span class="model-quick__required">*</span>
          </span>
          <el-input
            v-model="dimensions"
            inputmode="numeric"
            placeholder="选择模型后带入模型卡片默认值"
          />
        </label>
        <p class="model-quick__hint">
          按所选模型卡片的 dimensions 默认值带入，可修改；必填且必须是正整数。
        </p>
      </div>

      <template v-if="!isEdit">
        <div v-if="manualNames.length" class="model-quick__manual-list">
          <div v-for="(_, index) in manualNames" :key="index" class="model-quick__manual-row">
            <el-input
              v-model="manualNames[index]"
              placeholder="输入模型 ID"
              autocomplete="off"
              spellcheck="false"
            />
            <DoodleBtn tone="paper" @click="removeManual(index)">移除</DoodleBtn>
          </div>
        </div>

        <div class="model-quick__actions">
          <DoodleBtn tone="paper" @click="addManual">＋ 添加模型</DoodleBtn>
          <span class="model-quick__hint">
            {{ isMulti ? "聊天模型可多选" : "该类型一次创建一个模型" }}
          </span>
        </div>
      </template>

      <div class="sketch-field model-quick__capabilities">
        <span class="sketch-field__label">
          支持的输入
          <span class="model-quick__required">*</span>
        </span>
        <el-checkbox-group v-model="inputTypes" class="model-quick__input-options">
          <el-checkbox value="text/plain">文本</el-checkbox>
          <el-checkbox value="image/*">图片</el-checkbox>
        </el-checkbox-group>
        <p class="model-quick__hint">
          新建默认勾选文本；编辑回填已保存声明；如果该模型支持读图，请同时勾选图片。至少选择一项。
        </p>
      </div>

      <details class="model-quick__advanced">
        <summary>高级参数（可选，默认不展开）</summary>
        <p class="model-quick__hint">{{ ADVANCED_HINT[selectedKind] }}</p>
        <p v-if="!credentialType" class="model-quick__hint">
          选择 API 协议后显示对应的 AgentScope 模型参数。
        </p>
        <p v-else-if="catalogLoading" class="model-quick__hint">模型参数加载中…</p>
        <p v-else-if="catalogNotice" class="model-quick__hint">{{ catalogNotice }}</p>
        <div v-else class="model-quick__params">
          <ModelParamsPanel
            :model-kind="selectedKind"
            :schema="parameterSchema"
            :parameters="parameters"
            @update:parameters="setParameters"
          />
        </div>
      </details>
    </div>
  </FormDialog>
</template>

<style src="./ModelQuickCreateDialog.style.css" scoped></style>
