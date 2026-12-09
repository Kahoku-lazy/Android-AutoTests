<script setup lang="ts">
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import type { ScoreCardView } from "../helpers/eval-view"

defineProps<{ cards: ScoreCardView[] }>()
</script>

<template>
  <div class="eval-scores">
    <article
      v-for="card in cards"
      :key="card.key"
      class="eval-score"
      :style="{ '--score-tone': `var(${card.tone})` }"
    >
      <header>
        <b>{{ card.label }}</b>
        <ControlChip v-if="card.warning" variant="status" :label="card.warning" tone="warning" />
      </header>
      <strong class="eval-score__num">{{ card.text }}</strong>
      <p class="eval-score__reason">{{ card.reason }}</p>
    </article>
  </div>
</template>

<style scoped>
.eval-scores {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--app-space-md);
}

.eval-score {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-xs);
  padding: var(--app-space-md);
  border: var(--size-stroke-hairline) solid color-mix(in srgb, var(--score-tone) 55%, transparent);
  border-radius: var(--app-radius-md);
  background: color-mix(in srgb, var(--score-tone) 10%, var(--app-tint-base));
  box-shadow: 3px 3px 0 0 color-mix(in srgb, var(--score-tone) 45%, transparent);
}

.eval-score header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--app-space-sm);
  font-size: var(--app-size-sm);
  color: var(--app-text-primary);
}

.eval-score__num {
  color: var(--score-tone);
  font-size: var(--app-size-2xl);
  line-height: var(--app-line-height-tight);
}

.eval-score__reason {
  margin: 0;
  color: var(--app-text-secondary);
  font-size: var(--app-size-sm);
  line-height: var(--app-line-height-normal);
}
</style>
