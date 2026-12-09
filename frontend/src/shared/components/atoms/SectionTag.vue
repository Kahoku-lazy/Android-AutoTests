<template>
  <span class="section-tag"><slot /></span>
</template>

<style scoped>
.section-tag {
  padding: var(--px-2) var(--app-space-sm);
  border: var(--px-1-5) solid var(--ink);
  border-radius: var(--app-radius-sm);
  background: var(--color-lime-94-s48-fill-ui);
  color: var(--app-text-secondary);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-bold);
}
</style>
