<script setup lang="ts">
import { computed, nextTick, ref, watch } from "vue"
import {
  ATTACHMENT_ACCEPT,
  COMPOSER_MAX_HEIGHT,
  canSubmit,
  composerHint,
  formatBytes,
  shouldSendOnKey,
} from "../helpers/composer"
import type { ThreadAttachment } from "../types"

const props = defineProps<{
  modelValue: string
  attachments: ThreadAttachment[]
  running: boolean
  locked: boolean
  uploading: boolean
}>()

const emit = defineEmits<{
  "update:modelValue": [value: string]
  "pick-files": [files: File[]]
  "remove-attachment": [id: number]
  "send": []
  "cancel": []
}>()

const input = ref<HTMLTextAreaElement | null>(null)
const picker = ref<HTMLInputElement | null>(null)

const hint = computed(() => composerHint(props.running, props.locked))
const submitable = computed(() =>
  canSubmit({
    text: props.modelValue,
    attachmentCount: props.attachments.length,
    running: props.running,
    locked: props.locked,
    uploading: props.uploading,
  }),
)

function resize(el: HTMLTextAreaElement): void {
  el.style.height = "auto"
  el.style.height = `${Math.min(el.scrollHeight, COMPOSER_MAX_HEIGHT)}px`
}

function onInput(event: Event): void {
  const el = event.target as HTMLTextAreaElement
  emit("update:modelValue", el.value)
  resize(el)
}

function onKeydown(event: KeyboardEvent): void {
  if (!shouldSendOnKey(event)) return
  event.preventDefault()
  if (submitable.value) emit("send")
}

function submit(): void {
  if (!submitable.value) return
  emit("send")
}

function openPicker(): void {
  picker.value?.click()
}

function onPick(event: Event): void {
  const el = event.target as HTMLInputElement
  const files = Array.from(el.files || [])
  el.value = ""
  if (files.length) emit("pick-files", files)
}

watch(
  () => props.modelValue,
  async () => {
    await nextTick()
    if (input.value) resize(input.value)
  },
)
</script>

<template>
  <div class="chat-composer">
    <ul v-if="attachments.length || uploading" class="chat-composer__pending">
      <li v-for="item in attachments" :key="item.id" class="chat-composer__chip">
        <img
          v-if="item.kind === 'image'"
          class="chat-composer__thumb"
          :src="`data:image/jpeg;base64,${item.thumb}`"
          :alt="item.name"
        />
        <span class="chat-composer__chip-name">{{ item.name }}</span>
        <span class="chat-composer__chip-size">{{ formatBytes(item.size) }}</span>
        <button
          type="button"
          class="chat-composer__chip-x"
          aria-label="移除附件"
          @click="emit('remove-attachment', item.id)"
        >
          ✕
        </button>
      </li>
      <li v-if="uploading" class="chat-composer__chip chat-composer__chip--busy">正在上传…</li>
    </ul>

    <div class="chat-composer__main">
      <button
        type="button"
        class="chat-composer__attach"
        :disabled="running || locked || uploading"
        @click="openPicker"
      >
        ＋ 附件
      </button>
      <textarea
        ref="input"
        class="chat-composer__input"
        :value="modelValue"
        rows="1"
        aria-label="消息"
        :placeholder="hint"
        :disabled="running"
        @input="onInput"
        @keydown="onKeydown"
      />
      <button type="button" class="chat-composer__send" :disabled="!submitable" @click="submit">
        发送
      </button>
      <button v-if="running" type="button" class="chat-composer__cancel" @click="emit('cancel')">
        取消
      </button>
      <input
        ref="picker"
        class="chat-composer__file"
        type="file"
        multiple
        :accept="ATTACHMENT_ACCEPT"
        @change="onPick"
      />
    </div>
  </div>
</template>

<style scoped>
.chat-composer {
  position: sticky;
  bottom: 0;
  display: flex;
  flex-direction: column;
  gap: var(--app-space-xs);
  padding: var(--app-space-sm) 0;
  background: var(--app-bg-card);
}

.chat-composer__pending {
  display: flex;
  flex-wrap: wrap;
  gap: var(--app-space-xs);
  margin: 0;
  padding: 0;
  list-style: none;
}

.chat-composer__chip {
  display: inline-flex;
  align-items: center;
  gap: var(--app-space-xs);
  max-width: 100%;
  padding: 2px var(--app-space-sm);
  border: 1px solid var(--app-border-strong);
  border-radius: 2px;
  background: var(--app-bg-card);
  color: var(--ink);
  font-size: var(--app-size-xs);
}

.chat-composer__chip--busy {
  color: var(--app-text-secondary);
}

.chat-composer__thumb {
  width: 24px;
  height: 24px;
  border: 1px solid var(--app-border-strong);
  border-radius: 2px;
  object-fit: cover;
}

.chat-composer__chip-name {
  overflow: hidden;
  max-width: 200px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.chat-composer__chip-size {
  color: var(--app-text-secondary);
}

.chat-composer__chip-x {
  border: 0;
  background: transparent;
  color: var(--app-text-secondary);
  font-family: inherit;
  font-size: var(--app-size-xs);
  line-height: 1;
  cursor: pointer;
}

.chat-composer__chip-x:hover {
  color: var(--app-status-danger-text);
}

.chat-composer__chip-x:focus-visible {
  outline: 2px solid var(--c-dashboard);
  outline-offset: 2px;
}

.chat-composer__main {
  display: flex;
  align-items: flex-end;
  gap: var(--app-space-sm);
}

.chat-composer__attach {
  flex: none;
  min-height: 36px;
  padding: 0 var(--app-space-md);
  border: 2px solid var(--ink);
  border-radius: 2px;
  background: var(--app-bg-card);
  color: var(--ink);
  font-family: inherit;
  font-size: var(--app-size-sm);
  cursor: pointer;
}

.chat-composer__attach:hover:not(:disabled) {
  background: var(--app-highlight);
}

.chat-composer__attach:disabled {
  color: var(--app-text-secondary);
  cursor: not-allowed;
}

.chat-composer__attach:focus-visible {
  outline: 2px solid var(--c-dashboard);
  outline-offset: 2px;
}

.chat-composer__input {
  flex: 1;
  min-width: 0;
  min-height: 36px;
  padding: var(--app-space-xs) var(--app-space-sm);
  border: 2px solid var(--ink);
  border-radius: 2px;
  background: var(--app-bg-card);
  color: var(--ink);
  font-family: inherit;
  font-size: var(--app-size-sm);
  line-height: var(--app-line-height-normal);
  resize: none;
  overflow-y: auto;
}

.chat-composer__input:focus-visible {
  outline: 2px solid var(--c-dashboard);
  outline-offset: 2px;
}

.chat-composer__send {
  flex: none;
  min-height: 36px;
  padding: 0 var(--app-space-lg);
  border: 2.5px solid var(--ink);
  border-radius: 2px;
  background: var(--assistant-marker-gradient);
  color: var(--ink);
  font-family: inherit;
  font-size: var(--app-size-sm);
  font-weight: var(--app-font-weight-heavy);
  box-shadow: 3px 3px 0 0 var(--ink);
  cursor: pointer;
  transition:
    transform var(--app-duration-fast) var(--app-ease),
    box-shadow var(--app-duration-fast) var(--app-ease);
}

.chat-composer__send:hover:not(:disabled) {
  transform: translate(-1px, -1px);
  box-shadow: 4px 4px 0 0 var(--ink);
}

.chat-composer__send:active:not(:disabled) {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0 0 var(--ink);
}

.chat-composer__send:focus-visible {
  outline: 2px solid var(--c-dashboard);
  outline-offset: 2px;
}

.chat-composer__send:disabled {
  background: var(--app-bg-subtle);
  color: var(--app-text-secondary);
  box-shadow: none;
  cursor: not-allowed;
}

.chat-composer__cancel {
  flex: none;
  min-height: 36px;
  padding: 0 var(--app-space-md);
  border: 2px solid var(--app-status-danger-text);
  border-radius: 2px;
  background: var(--app-bg-card);
  color: var(--app-status-danger-text);
  font-family: inherit;
  font-size: var(--app-size-sm);
  cursor: pointer;
}

.chat-composer__cancel:focus-visible {
  outline: 2px solid var(--c-dashboard);
  outline-offset: 2px;
}

.chat-composer__file {
  display: none;
}

@media (prefers-reduced-motion: reduce) {
  .chat-composer__send,
  .chat-composer__send:hover:not(:disabled),
  .chat-composer__send:active:not(:disabled) {
    transform: none;
    transition: none;
  }
}
</style>
