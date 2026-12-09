<script setup lang="ts">
import { computed, onMounted, ref } from "vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import { avatarUrl } from "../api/assistants"
import { markerVars } from "../helpers/marker"
import type { MarkerTile } from "../types"

const props = withDefaults(
  defineProps<{
    item: MarkerTile
    index: number
    canEdit?: boolean
    canPublish?: boolean
    error?: string
  }>(),
  {
    canEdit: true,
    canPublish: false,
    error: "",
  },
)
const emit = defineEmits<{ edit: []; publish: [] }>()

const src = ref("")

const title = computed(() =>
  props.item.kind === "assistant" ? props.item.card.display_name : props.item.card.name,
)

const AGENT_KIND_LABELS = {
  executor: "执行者",
  verifier: "验收者",
  planner: "规划者",
} as const

const detail = computed(() => {
  if (props.item.kind !== "assistant") {
    return `${props.item.card.executor_name} → ${props.item.card.verifier_name}`
  }
  const card = props.item.card
  const kind = card.agent_kind ? AGENT_KIND_LABELS[card.agent_kind] : ""
  return [card.model_name || "未选择模型", kind].filter(Boolean).join(" · ")
})

const executorLine = computed(() => {
  if (props.item.kind !== "workflow") return ""
  if (props.item.card.orchestration === "team") return `队长：${props.item.card.leader_name}`
  return `执行者：${props.item.card.executor_name}`
})

const verifierLine = computed(() => {
  if (props.item.kind !== "workflow") return ""
  if (props.item.card.orchestration === "team") return `成员：${props.item.card.member_count} 名`
  return `验收者：${props.item.card.verifier_name}`
})

const avatar = computed(() => (props.item.kind === "assistant" ? src.value : ""))

const isDraft = computed(() => props.item.card.release_state === "draft")

const showPublish = computed(() => isDraft.value && props.canPublish)

onMounted(async () => {
  if (props.item.kind === "assistant" && props.item.card.has_avatar) {
    src.value = await avatarUrl(props.item.card.assistant_id)
  }
})
</script>

<template>
  <article
    v-if="item.kind === 'assistant'"
    class="surface card--center assistant-card"
    :style="markerVars(item.card.marker)"
    :data-tilt="index % 3"
  >
    <span class="assistant-card__pin" aria-hidden="true" />
    <span v-if="isDraft" class="card-draft"
      ><ControlChip variant="status" tone="warning" label="草稿"
    /></span>
    <img v-if="avatar" class="assistant-card__avatar" :src="avatar" alt="" />
    <span v-else class="assistant-card__swatch" aria-hidden="true" />
    <AppTooltip :content="title"
      ><h3 class="assistant-card__name">{{ title }}</h3></AppTooltip
    >
    <AppTooltip :content="detail"
      ><p class="assistant-card__role">{{ detail }}</p></AppTooltip
    >
    <div class="assistant-card__actions">
      <button
        v-if="canEdit !== false"
        type="button"
        class="control-key assistant-card__action assistant-card__action--config"
        @click="emit('edit')"
      >
        配置
      </button>
      <button
        v-if="showPublish"
        type="button"
        class="control-key assistant-card__action assistant-card__action--publish"
        @click="emit('publish')"
      >
        发布
      </button>
    </div>
    <p v-if="error" class="assistant-card__error">{{ error }}</p>
  </article>

  <article
    v-else
    class="surface card--peer sop-card"
    :style="markerVars(item.card.marker)"
    :data-tilt="index % 3"
  >
    <span class="sop-card__tape" aria-hidden="true" />
    <span v-if="isDraft" class="card-draft"
      ><ControlChip variant="status" tone="warning" label="草稿"
    /></span>
    <AppTooltip :content="title"
      ><h3 class="sop-card__name">{{ title }}</h3></AppTooltip
    >
    <AppTooltip :content="executorLine">
      <p class="sop-card__line">{{ executorLine }}</p>
    </AppTooltip>
    <AppTooltip :content="verifierLine">
      <p class="sop-card__line">{{ verifierLine }}</p>
    </AppTooltip>
    <div class="sop-card__trail">
      <button
        v-if="canEdit !== false"
        type="button"
        class="control-key sop-card__action sop-card__action--config"
        @click="emit('edit')"
      >
        配置
      </button>
      <button
        v-if="showPublish"
        type="button"
        class="control-key sop-card__action sop-card__action--publish"
        @click="emit('publish')"
      >
        发布
      </button>
    </div>
    <p v-if="error" class="sop-card__error">{{ error }}</p>
  </article>
</template>

<style scoped>
.assistant-card {
  --assistant-marker-soft: color-mix(in srgb, var(--assistant-marker) 34%, var(--app-tint-base));

  transition:
    transform var(--app-duration) var(--app-ease),
    box-shadow var(--app-duration) var(--app-ease);
}

.assistant-card__pin {
  position: absolute;
  top: -6px;
  left: 50%;
  width: var(--px-12);
  height: var(--px-12);
  border-radius: 50%;
  background: var(--assistant-marker);
  box-shadow: 0 0 0 3px var(--app-bg-card);
  transform: translateX(-50%);
}

.assistant-card[data-tilt="0"],
.sop-card[data-tilt="0"] {
  transform: rotate(-0.8deg);
}
.assistant-card[data-tilt="1"],
.sop-card[data-tilt="1"] {
  transform: rotate(0.6deg);
}
.assistant-card[data-tilt="2"],
.sop-card[data-tilt="2"] {
  transform: rotate(-0.3deg);
}

.assistant-card:hover {
  transform: rotate(0deg) translate(-2px, -2px);
  box-shadow: 4px 4px 0 0 color-mix(in srgb, var(--assistant-marker) 32%, transparent);
}

.assistant-card__name {
  margin: 0;
  max-width: 100%;
  overflow: hidden;
  color: var(--ink);
  font-size: var(--app-size-18);
  font-weight: var(--app-font-weight-semibold);
  line-height: var(--app-line-height-tight);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.assistant-card__avatar,
.assistant-card__swatch {
  flex: none;
  width: var(--px-88);
  height: var(--px-88);
  border: var(--size-stroke-sketch) solid var(--ink);
  border-radius: 50%;
}

.assistant-card__avatar {
  object-fit: cover;
}

.assistant-card__swatch {
  background: linear-gradient(
    165deg,
    var(--assistant-marker) 0%,
    var(--assistant-marker-soft) 100%
  );
}

.assistant-card__role {
  margin: 0;
  max-width: 100%;
  overflow: hidden;
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
  line-height: var(--app-line-height-snug);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sop-card {
  transition:
    transform var(--app-duration) var(--app-ease),
    border-color var(--app-duration) var(--app-ease),
    box-shadow var(--app-duration) var(--app-ease);
}

.sop-card__tape {
  position: absolute;
  top: -12px;
  left: 50%;
  width: var(--px-88);
  height: var(--px-26);
  border-radius: 2px;
  background: color-mix(in srgb, var(--assistant-marker) 22%, var(--color-white-100-s00-fill-ui));
  pointer-events: none;
  transform: translateX(-50%) rotate(-2deg);
}

.sop-card:hover {
  border-color: color-mix(in srgb, var(--assistant-marker) 40%, var(--ink));
  box-shadow: 3px 3px 0 0 color-mix(in srgb, var(--assistant-marker) 25%, transparent);
  transform: rotate(0deg) translate(-2px, -2px);
}

.sop-card__name {
  margin: 0;
  max-width: 100%;
  overflow: hidden;
  color: var(--ink);
  font-size: var(--app-size-18);
  font-weight: var(--app-font-weight-semibold);
  line-height: var(--app-line-height-tight);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sop-card__line {
  margin: 0;
  max-width: 100%;
  overflow: hidden;
  color: var(--app-text-secondary);
  font-size: var(--app-size-14);
  line-height: var(--app-line-height-normal);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.assistant-card__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: var(--app-space-sm);
  margin-top: var(--app-space-xs);
}

.sop-card__trail {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  margin-top: var(--app-space-md);
}

.card-draft {
  position: absolute;
  top: 8px;
  right: 8px;
}

.assistant-card__error,
.sop-card__error {
  margin: 0;
  max-width: 100%;
  color: var(--app-marker-red);
  font-size: var(--app-size-xs);
  font-weight: var(--app-font-weight-bold);
  line-height: var(--app-line-height-snug);
  text-align: center;
}

@media (prefers-reduced-motion: reduce) {
  .assistant-card[data-tilt],
  .sop-card[data-tilt],
  .assistant-card:hover,
  .sop-card:hover {
    transform: none;
    transition: none;
  }
}
</style>
