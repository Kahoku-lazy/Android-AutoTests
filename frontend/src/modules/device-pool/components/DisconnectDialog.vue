<script setup lang="ts">
import ConfirmDialog from "@/shared/components/patterns/ConfirmDialog.vue"

withDefaults(
  defineProps<{
    visible?: boolean
    serial?: string
    model?: string
  }>(),
  {
    visible: false,
    serial: "",
    model: "",
  },
)

const emit = defineEmits<{
  confirm: []
  cancel: []
}>()
</script>

<template>
  <ConfirmDialog
    :model-value="visible"
    title="删除设备"
    severity="danger"
    confirm-text="删除"
    @confirm="emit('confirm')"
    @cancel="emit('cancel')"
  >
    <div class="disconnect-body">
      <p>
        确定要删除局域网设备
        <strong>{{ serial }}</strong>
        <template v-if="model">({{ model }})</template>
        吗？
      </p>
      <p class="disconnect-warning">删除后该设备将从设备池移除。</p>
    </div>
  </ConfirmDialog>
</template>

<style scoped>
.disconnect-body {
  margin-bottom: var(--app-space-md);
}
.disconnect-warning {
  background: var(--app-status-warning-bg);
  color: var(--app-warning-text);
  padding: var(--app-space-10);
  border-radius: var(--app-radius-sm);
  margin-top: var(--app-space-sm);
  border: var(--size-stroke-hairline) solid var(--app-border-subtle);
}
</style>
