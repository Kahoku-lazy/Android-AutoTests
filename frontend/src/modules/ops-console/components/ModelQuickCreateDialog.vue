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
  KIND_LEAD,
  providerId,
  credentialType,
  onCredentialChange,
  currentCredentials,
  formatter,
  FORMATTER_OPTIONS,
  baseUrl,
  apiKey,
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
          :placeholder="isEdit ? '留空表示不修改，输入则覆盖保存' : '输入 API 密钥'"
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

      <div v-if="isEdit" class="sketch-field model-quick__edit-model">
        <span class="sketch-field__label">模型名称</span>
        <div class="model-quick__edit-row">
          <el-input
            v-model="editModelName"
            placeholder="输入模型 ID"
            autocomplete="off"
            spellcheck="false"
          />
          <el-checkbox
            :model-value="supportsImageFor(editModelName)"
            :disabled="!editModelName.trim()"
            class="model-quick__image-toggle"
            @update:model-value="setImageSupport(editModelName, $event)"
          >
            支持图片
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
              支持图片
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
              支持图片
            </el-checkbox>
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
            <el-checkbox
              :model-value="supportsImageFor(manualNames[index])"
              :disabled="!manualNames[index].trim()"
              class="model-quick__image-toggle"
              @update:model-value="setImageSupport(manualNames[index], $event)"
            >
              支持图片
            </el-checkbox>
            <DoodleBtn tone="paper" @click="removeManual(index)">移除</DoodleBtn>
          </div>
        </div>

        <div class="model-quick__actions">
          <DoodleBtn tone="paper" @click="addManual">＋ 添加模型</DoodleBtn>
          <span class="model-quick__hint">
            {{ isMulti ? "聊天模型可多选" : "该类型一次创建一个模型" }}
          </span>
        </div>
        <p class="model-quick__hint">每个模型 ID 可单独勾选「支持图片」；文本默认支持。</p>
      </template>

      <label v-if="selectedKind === 'chat'" class="sketch-field">
        <span class="sketch-field__label">消息格式器</span>
        <el-select v-model="formatter" placeholder="请选择消息格式器">
          <el-option
            v-for="item in FORMATTER_OPTIONS"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
        <p class="model-quick__hint">
          决定消息转换为模型请求的格式；平台目前仅支持 DeepSeek、自定义 OpenAI 与 DashScope。
        </p>
      </label>
    </div>
  </FormDialog>
</template>

<style src="./ModelQuickCreateDialog.style.css" scoped></style>
