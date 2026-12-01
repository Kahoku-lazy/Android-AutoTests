<script setup lang="ts">
defineProps<{ value: string }>()
</script>

<template>
  <svg class="part-no" viewBox="0 0 22 22" role="img" :aria-label="`编号 ${value}`">
    <rect
      x="1"
      y="1"
      width="20"
      height="20"
      rx="3.5"
      fill="none"
      stroke="currentColor"
      stroke-width="1.8"
    />
    <text class="part-no__text" x="11" y="15.2" text-anchor="middle" fill="currentColor">
      {{ value }}
    </text>
  </svg>
</template>

<style scoped>
.part-no {
  flex: 0 0 auto;
  width: 24px;
  height: 24px;
  color: var(--part-accent, var(--c-ai));
  font-family: var(--app-font-card-number);
}

.part-no__text {
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-heavy);
}
</style>
