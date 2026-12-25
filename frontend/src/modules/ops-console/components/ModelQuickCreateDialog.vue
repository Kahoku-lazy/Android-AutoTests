<script setup lang="ts">
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import FilterTabs from "@/shared/components/FilterTabs.vue"
import FormDialog from "@/shared/components/patterns/FormDialog.vue"
import type { OpsModelConfig } from "../types"
import { useModelQuickDialog } from "../composables/useModelQuickDialog"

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
  providerId,
  credentialType,
  onCredentialChange,
  currentCredentials,
  baseUrl,
  apiKey,
  discovering,
  discoverModels,
  editModelName,
  candidates,
  isMulti,
  selectedNames,
  radioName,
  dimensions,
  supportsImageFor,
  setImageSupport,
  manualNames,
  removeManual,
  addManual,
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
        模型类型：{{ selectedKind === "embedding" ? "向量" : "聊天" }}
      </p>

      <label class="sketch-field">
        <span class="sketch-field__label">厂商名称</span>
        <el-input
          v-model="providerId"
          autocomplete="off"
          spellcheck="false"
        />
      </label>

      <div class="model-quick__field-grid">
        <label class="sketch-field">
          <span class="sketch-field__label">API 协议</span>
          <el-select v-model="credentialType" @change="onCredentialChange">
            <el-option
              v-for="item in currentCredentials"
              :key="item.type"
              :label="item.label"
              :value="item.type"
            />
          </el-select>
        </label>
        <label class="sketch-field">
          <span class="sketch-field__label">API 地址</span>
          <el-input
            v-model="baseUrl"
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
          autocomplete="off"
        />
      </label>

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

      <div v-if="isEdit" class="sketch-field model-quick__edit-model">
        <span class="sketch-field__label">模型名称</span>
        <div class="model-quick__edit-row">
          <el-input
            v-model="editModelName"
            autocomplete="off"
            spellcheck="false"
          />
          <el-checkbox
            :model-value="supportsImageFor(editModelName)"
            :disabled="!editModelName.trim()"
            class="model-quick__image-toggle"
            @update:model-value="setImageSupport(editModelName, $event)"
          >
            图片
          </el-checkbox>
        </div>
      </div>

      <div v-if="candidates.length" class="model-quick__results">
        <div class="model-quick__results-head">
          <span>{{ `已加载 ${candidates.length} 个候选模型` }}</span>
          <span>{{ isMulti ? "可多选" : "单选" }}</span>
        </div>
        <el-checkbox-group v-if="isMulti" v-model="selectedNames" class="model-quick__list">
          <div v-for="item in candidates" :key="item.name" class="model-quick__row">
            <el-checkbox :value="item.name">{{ item.name }}</el-checkbox>
            <el-checkbox
              :model-value="supportsImageFor(item.name)"
              class="model-quick__image-toggle"
              @update:model-value="setImageSupport(item.name, $event)"
            >
              图片
            </el-checkbox>
          </div>
        </el-checkbox-group>
        <el-radio-group v-else v-model="radioName" class="model-quick__list">
          <div v-for="item in candidates" :key="item.name" class="model-quick__row">
            <el-radio :value="item.name">{{ item.name }}</el-radio>
            <el-checkbox
              v-if="!isEdit"
              :model-value="supportsImageFor(item.name)"
              class="model-quick__image-toggle"
              @update:model-value="setImageSupport(item.name, $event)"
            >
              图片
            </el-checkbox>
          </div>
        </el-radio-group>
      </div>

      <div v-if="selectedKind === 'embedding'" class="model-quick__dimension">
        <label class="sketch-field">
          <span class="sketch-field__label">
            向量维度
            <span class="model-quick__required">*</span>
          </span>
          <el-input
            v-model="dimensions"
            inputmode="numeric"
          />
        </label>
      </div>

      <template v-if="!isEdit">
        <div v-if="manualNames.length" class="model-quick__manual-list">
          <div v-for="(_, index) in manualNames" :key="index" class="model-quick__manual-row">
            <el-input
              v-model="manualNames[index]"
              autocomplete="off"
              spellcheck="false"
            />
            <el-checkbox
              :model-value="supportsImageFor(manualNames[index])"
              :disabled="!manualNames[index].trim()"
              class="model-quick__image-toggle"
              @update:model-value="setImageSupport(manualNames[index], $event)"
            >
              图片
            </el-checkbox>
            <DoodleBtn
              class="model-quick__remove"
              tone="paper"
              aria-label="删除模型"
              title="删除模型"
              @click="removeManual(index)"
            >
              <svg
                class="model-quick__remove-icon"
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
            </DoodleBtn>
          </div>
        </div>

        <div class="model-quick__actions">
          <DoodleBtn tone="paper" @click="addManual">＋ 添加模型</DoodleBtn>
        </div>
      </template>
    </div>
  </FormDialog>
</template>

<style src="./ModelQuickCreateDialog.style.css" scoped></style>
