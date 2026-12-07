<script setup lang="ts">
import AppTooltip from "@/shared/components/AppTooltip.vue"

const props = withDefaults(
  defineProps<{
    page: number
    totalPages: number
    count?: number
    unit?: string
  }>(),
  { unit: "条" },
)

const emit = defineEmits<{ change: [page: number] }>()

function go(delta: number): void {
  const next = props.page + delta
  if (next < 1 || next > props.totalPages) return
  emit("change", next)
}
</script>

<template>
  <div class="control-pager">
    <slot name="lead" />
    <span class="control-pager__info">
      第 {{ page }} / {{ totalPages }} 页<template v-if="count !== undefined">
        · 共 {{ count }} {{ unit }}</template
      >
    </span>
    <AppTooltip content="上一页">
      <button
        type="button"
        class="control-key control-key--lg"
        aria-label="上一页"
        :disabled="page <= 1"
        @click="go(-1)"
      >
        <svg
          class="control-key__icon"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2.5"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="M15 5 8 12l7 7" />
        </svg>
      </button>
    </AppTooltip>
    <AppTooltip content="下一页">
      <button
        type="button"
        class="control-key control-key--lg"
        aria-label="下一页"
        :disabled="page >= totalPages"
        @click="go(1)"
      >
        <svg
          class="control-key__icon"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2.5"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="M9 5l7 7-7 7" />
        </svg>
      </button>
    </AppTooltip>
  </div>
</template>
