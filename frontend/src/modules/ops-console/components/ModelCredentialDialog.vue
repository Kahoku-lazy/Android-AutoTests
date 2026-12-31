<script setup lang="ts">
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import FormDialog from "@/shared/components/patterns/FormDialog.vue"
import { useModelCredentialDialog } from "../composables/useModelCredentialDialog"

const props = defineProps<{ modelValue: boolean }>()
const emit = defineEmits<{
  "update:modelValue": [value: boolean]
  "saved": []
}>()

const {
  open,
  protocolOptions,
  name,
  apiProtocol,
  baseUrl,
  apiKey,
  keyRequired,
  models,
  loaded,
  loadingModels,
  saving,
  loadError,
  loadModels,
  save,
} = useModelCredentialDialog(props, emit)
</script>

<template>
  <FormDialog
    v-model="open"
    title="配置模型"
    submit-text="保存"
    size="wide"
    :submitting="saving"
    :submit-disabled="loadingModels"
    @submit="save"
  >
    <div class="sketch-kit model-credential">
      <label class="sketch-field">
        <span class="sketch-field__label">
          配置名称
          <span class="model-credential__required">*</span>
        </span>
        <el-input
          v-model="name"
          maxlength="64"
          autocomplete="off"
          spellcheck="false"
        />
      </label>

      <label class="sketch-field">
        <span class="sketch-field__label">API 协议</span>
        <el-select v-model="apiProtocol">
          <el-option
            v-for="item in protocolOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
      </label>

      <label class="sketch-field">
        <span class="sketch-field__label">
          API 地址
          <span class="model-credential__required">*</span>
        </span>
        <el-input
          v-model="baseUrl"
          autocomplete="off"
          spellcheck="false"
        />
      </label>

      <label class="sketch-field">
        <span class="sketch-field__label">
          API 密钥
          <span v-if="keyRequired" class="model-credential__required">*</span>
        </span>
        <el-input
          v-model="apiKey"
          type="password"
          show-password
          autocomplete="off"
        />
      </label>

      <div class="model-credential__divider" />

      <div class="model-credential__head">
        <span class="model-credential__title">模型</span>
        <DoodleBtn
          tone="paper"
          :loading="loadingModels"
          :disabled="loadingModels || saving"
          @click="loadModels"
        >
          {{ loadingModels ? "加载中…" : "加载模型" }}
        </DoodleBtn>
      </div>

      <p v-if="loadError" class="model-credential__error">{{ loadError }}</p>

      <div v-if="loaded" class="model-credential__results">
        <div class="model-credential__caption">共 {{ models.length }} 个可用模型</div>
        <div v-if="models.length" class="model-credential__table-wrap">
          <table class="model-credential__table">
            <thead>
              <tr>
                <th>模型 ID</th>
                <th>显示名称</th>
                <th>归属方</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in models" :key="item.model_id">
                <td class="model-credential__model-id">{{ item.model_id }}</td>
                <td>{{ item.display_name || "—" }}</td>
                <td>{{ item.owned_by || "—" }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else class="model-credential__empty">该 API 未返回可用模型</div>
      </div>
    </div>
  </FormDialog>
</template>

<style src="./ModelCredentialDialog.style.css" scoped></style>
