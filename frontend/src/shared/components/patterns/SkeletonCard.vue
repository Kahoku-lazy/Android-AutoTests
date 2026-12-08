<script setup>
defineProps({
  lines: { type: Number, default: 4 },
  variant: { type: String, default: "card" },
})
</script>

<template>
  <div class="skeleton-card" :class="'skeleton-card--' + variant" role="status" aria-label="加载中">
    <div
      v-for="i in lines"
      :key="i"
      class="skeleton-card__bar"
      :class="variant === 'card' ? 'skeleton-card__bar--' + i : 'skeleton-card__bar--row'"
    />
  </div>
</template>

<style scoped>
.skeleton-card {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-10);
  padding: var(--app-space-xs) 0;
}
.skeleton-card__bar {
  --skeleton-shimmer-faint: var(--comp-skeleton-shimmer-faint);
  --skeleton-shimmer-base: var(--comp-skeleton-shimmer-base);
  background: linear-gradient(
    90deg,
    var(--skeleton-shimmer-faint) 25%,
    var(--skeleton-shimmer-base) 50%,
    var(--skeleton-shimmer-faint) 75%
  );
  background-size: 200% 100%;
  animation: skeleton-shimmer 1.4s linear infinite;
  border-radius: var(--app-radius-sm);
}

.skeleton-card__bar--1 {
  height: var(--px-60);
  border-radius: 3px 5px;
}
.skeleton-card__bar--2 {
  width: 55%;
  height: var(--px-24);
}
.skeleton-card__bar--3 {
  width: 80%;
  height: var(--px-12);
}
.skeleton-card__bar--4 {
  height: var(--px-24);
  margin-top: var(--app-space-2);
}

.skeleton-card--list {
  gap: var(--app-space-sm);
}
.skeleton-card__bar--row {
  height: var(--px-20);
}

@keyframes skeleton-shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

@media (prefers-reduced-motion: reduce) {
  .skeleton-card__bar {
    animation: none;
  }
}
</style>
