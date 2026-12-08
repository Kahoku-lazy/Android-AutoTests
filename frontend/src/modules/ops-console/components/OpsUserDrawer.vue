<script setup lang="ts">
import { computed } from "vue"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import DetailDrawer from "@/shared/components/patterns/DetailDrawer.vue"
import { identityTone, OPS_DISABLE_HINT, OPS_IDENTITY_LABELS, OPS_RESET_HINT } from "../constants"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import type { OpsUser } from "../types"

const props = defineProps<{
  modelValue: boolean
  user: OpsUser | null
  busy: boolean

  canManage: boolean

  canGrant: boolean

  oneTimePassword: string
}>()

const emit = defineEmits<{
  "update:modelValue": [value: boolean]
  "toggle": [user: OpsUser]
  "reset": [user: OpsUser]
  "grant": [user: OpsUser, enabled: boolean]
}>()

const roleHint = computed(() => {
  if (!props.user) return ""
  if (props.canManage) return ""
  if (props.user.identity === "superuser") return "超级管理员账号不能被停用或注销。"
  return "运营账号不能被停用或注销。"
})
</script>

<template>
  <DetailDrawer
    :model-value="modelValue"
    title="账号详情"
    @update:model-value="emit('update:modelValue', $event)"
  >
    <EmptyState v-if="!user" icon="👤" text="没有选中账号" hint="请在列表里点一行" />

    <div v-else class="ops-detail">
      <div class="ops-detail__head">
        <h2 class="ops-detail__name">{{ user.username }}</h2>
        <ControlChip
          :label="OPS_IDENTITY_LABELS[user.identity]"
          :tone="identityTone(user.identity)"
        />
        <span class="ops-state" :class="user.is_active ? 'ops-state--on' : 'ops-state--off'">
          {{ user.is_active ? "启用中" : "已停用" }}
        </span>
      </div>

      <dl class="ops-meta">
        <dt>邮箱</dt>
        <dd>{{ user.email || "—" }}</dd>
        <dt>注册时间</dt>
        <dd>{{ user.date_joined || "—" }}</dd>
        <dt>最后登录</dt>
        <dd>{{ user.last_login || "从未登录" }}</dd>
      </dl>

      <div v-if="oneTimePassword" class="ops-secret" role="status">
        <p class="ops-secret__title">一次性新密码</p>
        <code class="ops-secret__value">{{ oneTimePassword }}</code>
        <p class="ops-secret__hint">{{ OPS_RESET_HINT }}</p>
      </div>

      <p v-if="roleHint" class="ops-hint">{{ roleHint }}</p>

      <div class="ops-actions">
        <DoodleBtn
          v-if="user.is_active"
          tone="danger"
          :disabled="!canManage || busy"
          @click="emit('toggle', user)"
        >
          停用账号
        </DoodleBtn>
        <DoodleBtn v-else tone="teal" :disabled="!canManage || busy" @click="emit('toggle', user)">
          恢复启用
        </DoodleBtn>
        <DoodleBtn tone="paper" :disabled="!canManage || busy" @click="emit('reset', user)">
          重置密码
        </DoodleBtn>
        <DoodleBtn
          v-if="canGrant && user.identity === 'user'"
          tone="yellow"
          :disabled="busy"
          @click="emit('grant', user, true)"
        >
          设为运营
        </DoodleBtn>
        <DoodleBtn
          v-if="canGrant && user.identity === 'operator'"
          tone="paper"
          :disabled="busy"
          @click="emit('grant', user, false)"
        >
          取消运营
        </DoodleBtn>
      </div>

      <p class="ops-hint">{{ OPS_DISABLE_HINT }}</p>
    </div>
  </DetailDrawer>
</template>

<style scoped>
.ops-detail {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-md);
}

.ops-detail__head {
  display: flex;
  align-items: center;
  gap: var(--app-space-xs);
  flex-wrap: wrap;
}

.ops-detail__name {
  margin: 0;
  font-size: var(--app-size-xl);
  font-weight: var(--app-font-weight-semibold);
  line-height: var(--app-line-height-tight);
  color: var(--app-text-primary);
}

.ops-meta {
  display: grid;
  grid-template-columns: var(--ops-label-col) 1fr;
  gap: var(--app-space-xs) var(--app-space-sm);
  margin: 0;
  padding: var(--app-space-sm) var(--app-space-md);
  border: var(--ops-stroke) solid var(--app-border-light);
  border-radius: var(--app-radius-md);
  background: var(--app-bg-subtle);
}

.ops-meta dt {
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
}

.ops-meta dd {
  margin: 0;
  color: var(--app-text-primary);
  font-size: var(--app-size-xs);
  word-break: break-all;
}

.ops-secret {
  padding: var(--app-space-sm) var(--app-space-md);
  border: var(--ops-stroke) solid var(--ink);
  border-radius: var(--app-radius-md);
  background: var(--app-bg-card);
  box-shadow: var(--app-shadow-sm);
}

.ops-secret__title {
  margin: 0 0 var(--app-space-xs);
  font-size: var(--app-size-xs);
  color: var(--app-text-secondary);
}

.ops-secret__value {
  display: block;
  font-family: var(--app-font-mono);
  font-size: var(--app-size-md);
  color: var(--app-text-primary);
  letter-spacing: var(--ops-letter-spacing);
}

.ops-secret__hint {
  margin: var(--app-space-xs) 0 0;
  font-size: var(--app-size-xs);
  color: var(--app-text-secondary);
}

.ops-hint {
  margin: 0;
  font-size: var(--app-size-xs);
  color: var(--app-text-secondary);
  line-height: var(--ops-line-height-hint);
}

.ops-actions {
  display: flex;
  gap: var(--app-space-sm);
  flex-wrap: wrap;
}

.ops-detail .ops-actions :deep(.doodle-btn) {
  min-height: var(--size-control-sm);
  padding: 0 var(--ops-chip-pad-x);
  border: var(--ops-stroke-strong) solid var(--ink);
  border-radius: var(--radius-rect);
  background: var(--color-white-100-s00-fill-ui);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-regular);
  box-shadow: none;
  transition: background-color var(--app-duration-fast) var(--app-ease);
}

.ops-detail .ops-actions :deep(.doodle-btn:hover:not(:disabled):not(.is-disabled)) {
  transform: none;
  box-shadow: none;
  background: var(--app-highlight);
}

.ops-detail .ops-actions :deep(.doodle-btn:active:not(:disabled):not(.is-disabled)) {
  transform: none;
  box-shadow: none;
  background: var(--app-bg-subtle);
}

.ops-detail .ops-actions :deep(.doodle-btn--danger) {
  border-color: color-mix(in srgb, var(--app-status-danger-text) 72%, transparent);
  color: var(--app-status-danger-text);
}

.ops-detail .ops-actions :deep(.doodle-btn--yellow) {
  border-color: var(--ink);
  background: var(--c-dashboard);
  color: var(--app-text-primary);
}

.ops-detail .ops-actions :deep(.doodle-btn--yellow:hover:not(:disabled):not(.is-disabled)) {
  background: var(--app-highlight);
}

.ops-detail .ops-actions :deep(.doodle-btn:disabled) {
  border-color: var(--hairline-soft);
  background: var(--color-white-100-s00-fill-ui);
  color: var(--app-text-secondary);
}

.ops-identity {
  display: inline-flex;
  align-items: center;
  padding: var(--ops-chip-pad-y) var(--ops-chip-pad-x);
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  border-radius: var(--radius-rect);
  border: var(--ops-stroke-strong) solid var(--ink);
  background: color-mix(in srgb, var(--app-table-bg) 55%, var(--app-bg-card));
  color: var(--app-text-primary);
}

.ops-identity--superuser {
  background: color-mix(in srgb, var(--c-element) 32%, var(--app-bg-card));
}

.ops-identity--operator {
  background: color-mix(in srgb, var(--c-ops) 30%, var(--app-bg-card));
}

.ops-identity--user {
  border-color: var(--app-border-strong);
}

.ops-state {
  display: inline-flex;
  align-items: center;
  padding: var(--ops-chip-pad-y) var(--ops-chip-pad-x);
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-regular);
  border-radius: var(--radius-rect);
  border: var(--ops-stroke-strong) solid var(--ink);
}

.ops-state--on {
  color: var(--app-status-success-text);
  background: color-mix(in srgb, var(--c-device) 32%, var(--app-bg-card));
}

.ops-state--off {
  color: var(--app-status-danger-text);
  background: color-mix(in srgb, var(--c-runner) 45%, var(--app-bg-card));
}
</style>
