<template>
  <span class="section-tag"><slot /></span>
</template>

<style scoped>
.section-tag {
  padding: var(--px-2) var(--app-space-sm);
  border: var(--px-1) solid var(--color-blue-82-s98-fill-ui);
  border-radius: var(--app-radius-sm);
  background: var(--app-bg-page);
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
  font-weight: var(--app-font-weight-bold);
}
</style>
