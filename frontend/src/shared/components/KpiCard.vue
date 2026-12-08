<script setup lang="ts">
import { computed } from "vue"

const props = withDefaults(
  defineProps<{
    value?: string | number
    label?: string
    color?: string

    shape?: "diamond" | "triangle" | "square" | "circle"
    variant?: "kpi" | "entry"
    skin?: "paper" | "flat"

    live?: boolean

    deco?: "none" | "pin" | "tape"

    tilt?: number

    clickable?: boolean
  }>(),
  {
    value: "",
    label: "",
    color: "var(--c-dashboard)",
    shape: "diamond",
    variant: "kpi",
    skin: "paper",
    live: false,
    deco: "none",
    tilt: undefined,
    clickable: undefined,
  },
)

const emit = defineEmits<{
  click: [e: MouseEvent | KeyboardEvent]
}>()

const isEntry = computed(() => props.variant === "entry")

const isClickable = computed(() => {
  if (props.clickable !== undefined) return props.clickable

  return isEntry.value ? false : true
})

const rootStyle = computed(() => {
  const style: Record<string, string> = {
    "--kpi-accent": props.color,
  }
  if (props.tilt !== undefined) {
    style["--kpi-tilt"] = `${props.tilt}deg`
  }
  return style
})

function onActivate(e: MouseEvent | KeyboardEvent) {
  if (!isClickable.value) return
  emit("click", e)
}

function onKeydown(e: KeyboardEvent) {
  if (!isClickable.value) return
  if (e.key === "Enter" || e.key === " ") {
    e.preventDefault()
    onActivate(e)
  }
}
</script>

<template>
  <div
    class="kpi-card d-card d-card--accent"
    :class="[
      `kpi-card--${variant}`,
      {
        'is-clickable': isClickable,
        'has-deco': deco !== 'none',
        'kpi-card--flat': skin === 'flat',
      },
    ]"
    :style="rootStyle"
    :role="isClickable ? 'button' : undefined"
    :tabindex="isClickable ? 0 : undefined"
    @click="onActivate"
    @keydown="onKeydown"
  >
    <span v-if="deco === 'pin'" class="kpi-card__pin" aria-hidden="true" />
    <span v-if="deco === 'tape'" class="kpi-card__tape" aria-hidden="true" />

    <template v-if="!isEntry">
      <div
        class="kpi-card__shape"
        :class="`kpi-card__shape--${shape}`"
        :style="{ background: color }"
      >
        <span v-if="shape !== 'circle'" class="kpi-card__shape-inner" />
      </div>
      <div class="kpi-card__label">{{ label }}</div>
      <div class="kpi-card__value">
        <slot name="value">{{ value }}</slot>
      </div>
      <slot />
    </template>

    <template v-else>
      <div class="kpi-card__head">
        <span class="kpi-card__icon">
          <slot name="icon">
            <span class="kpi-card__icon-fallback" />
          </slot>
        </span>
        <span class="kpi-card__title">{{ label }}</span>
        <span v-if="live" class="kpi-card__live" aria-hidden="true" />
      </div>

      <div class="kpi-card__stat">
        <slot name="value">
          <strong class="kpi-card__value">{{ value }}</strong>
        </slot>
      </div>

      <slot />
    </template>
  </div>
</template>

<style scoped>
.kpi-card {
  --kpi-accent: var(--comp-kpi-accent);

  --kpi-pin-shadow: var(--comp-kpi-pin-shadow);
  --kpi-tape-border: var(--comp-kpi-tape-border);
  --kpi-icon-shadow: var(--comp-kpi-icon-shadow);
  --kpi-shape-border: var(--comp-kpi-shape-border);

  --kpi-live-pulse: var(--comp-kpi-live-pulse);
  --kpi-live-pulse-fade: var(--comp-kpi-live-pulse-fade);
  --kpi-tilt: var(--comp-kpi-tilt);
  --kpi-radius: var(--comp-kpi-radius);

  --card-accent: var(--kpi-accent);
  --card-bg: var(--comp-card-bg);
  --card-radius: var(--kpi-radius);
  --card-tilt: var(--kpi-tilt);

  transition:
    transform var(--app-duration) var(--app-ease),
    box-shadow var(--app-duration) var(--app-ease);
}

.kpi-card--flat {
  --card-bg: var(--comp-kpi-flat-bg);
  --card-shadow: var(--comp-kpi-flat-shadow-x) var(--comp-kpi-flat-shadow-y) 0 0
    color-mix(in srgb, var(--kpi-accent) var(--comp-kpi-flat-shadow-mix), var(--app-shadow-base));
}

.kpi-card.is-clickable {
  cursor: pointer;
}

.kpi-card.is-clickable:hover {
  transform: rotate(0deg) translate(-1px, -1px);
  box-shadow:
    5px 5px 0 0 color-mix(in srgb, var(--kpi-accent) 42%, var(--app-shadow-base)),
    9px 9px 0 0 color-mix(in srgb, var(--kpi-accent) 20%, var(--app-shadow-base)),
    13px 13px 0 0 color-mix(in srgb, var(--kpi-accent) 8%, var(--app-shadow-base));
}

.kpi-card--flat.is-clickable:hover {
  box-shadow: var(--comp-kpi-flat-hover-x) var(--comp-kpi-flat-hover-y) 0 0
    color-mix(in srgb, var(--kpi-accent) var(--comp-kpi-flat-shadow-mix), var(--app-shadow-base));
}

.kpi-card:focus-visible {
  outline: var(--size-stroke-base) solid var(--c-dashboard);
  outline-offset: 3px;
}

.kpi-card__pin,
.kpi-card__tape {
  position: absolute;
  z-index: var(--z-raised);
  pointer-events: none;
}

.kpi-card__pin {
  top: -7px;
  left: 50%;
  width: var(--px-12);
  height: var(--px-12);
  border-radius: 50%;
  border: var(--size-stroke-base) solid var(--ink);
  background: var(--kpi-accent);
  transform: translateX(-50%);
  box-shadow: 1px 2px 0 0 var(--kpi-pin-shadow);
}

.kpi-card__tape {
  top: -10px;
  left: 50%;
  width: var(--px-64);
  height: var(--px-18);
  transform: translateX(-50%) rotate(-2deg);
  opacity: 0.48;
  border: var(--size-stroke-hairline) solid var(--kpi-tape-border);
  background: repeating-linear-gradient(
    90deg,
    color-mix(in srgb, var(--kpi-accent) 70%, var(--color-white-100-s00-fill-ui)),
    color-mix(in srgb, var(--kpi-accent) 70%, var(--color-white-100-s00-fill-ui)) var(--px-8),
    var(--kpi-accent) var(--px-8),
    var(--kpi-accent) var(--px-16)
  );
}

.kpi-card--kpi {
  text-align: center;
  padding: var(--app-space-md) var(--app-space-lg) var(--app-space-sm);
  min-width: var(--px-120);
}

.kpi-card__shape {
  width: var(--px-22);
  height: var(--px-22);
  margin: 0 auto var(--app-space-10);
  border: var(--size-stroke-base) solid var(--kpi-shape-border);
  display: flex;
  align-items: center;
  justify-content: center;
}

.kpi-card__shape-inner {
  width: var(--px-6);
  height: var(--px-6);
  background: var(--card-bg);
  border-radius: 1px;
}

.kpi-card__shape--diamond {
  transform: rotate(45deg);
}

.kpi-card__shape--triangle {
  clip-path: polygon(50% 0%, 0% 100%, 100% 100%);
  border: none;
  width: var(--px-24);
  height: var(--px-20);
}

.kpi-card__shape--triangle .kpi-card__shape-inner {
  width: var(--px-5);
  height: var(--px-5);
  margin-top: var(--app-space-xs);
}

.kpi-card__shape--square {
  border-radius: 2px;
}

.kpi-card__shape--circle {
  border-radius: 50%;
}

.kpi-card__shape--circle .kpi-card__shape-inner {
  display: none;
}

.kpi-card--kpi .kpi-card__label {
  font-family: var(--app-font-card-title);
  font-size: var(--app-size-md);
  font-weight: var(--app-font-weight-bold);
  letter-spacing: var(--tracking-wide-md);
  margin-bottom: var(--app-space-2);

  color: var(--app-text-primary);
  font-synthesis: weight;
}

.kpi-card--kpi .kpi-card__value {
  font-family: var(--app-font-card-number);
  font-size: var(--app-size-2xl);
  font-weight: var(--app-font-weight-heavy);
  line-height: 1.1;

  background-image: linear-gradient(
    90deg,
    color-mix(in srgb, var(--kpi-accent) 48%, var(--ink)) 0%,
    color-mix(in srgb, var(--kpi-accent) 30%, var(--ink)) 100%
  );
  -webkit-background-clip: text;
  background-clip: text;
  color: color-mix(in srgb, var(--kpi-accent) 30%, var(--ink));
  -webkit-text-fill-color: transparent;
}

.kpi-card--entry {
  display: flex;
  flex-direction: column;
  min-height: var(--px-142);
  width: 100%;
  padding: var(--app-space-14) var(--app-space-12) var(--app-space-10);
}

.kpi-card__head {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  margin-bottom: var(--app-space-sm);
  min-width: 0;
}

.kpi-card__icon {
  width: var(--px-26);
  height: var(--px-26);
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border: var(--size-stroke-base) solid var(--ink);
  border-radius: var(--kpi-radius);
  background: var(--kpi-accent);
  color: var(--app-text-primary);
  box-shadow: 2px 2px 0 0 var(--kpi-icon-shadow);
}

.kpi-card__icon :deep(svg) {
  width: var(--px-14);
  height: var(--px-14);
  stroke: var(--ink);
  color: var(--app-text-primary);
}

.kpi-card__icon-fallback {
  width: var(--px-10);
  height: var(--px-10);
  background: var(--ink);
  opacity: 0.35;
}

.kpi-card__title {
  flex: 1;
  min-width: 0;
  font-family: var(--app-font-card-title);
  font-size: var(--app-size-lg);
  font-weight: var(--app-font-weight-bold);
  font-synthesis: weight;
  color: var(--app-text-primary);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  line-height: var(--app-line-height-tight);
}

.kpi-card__live {
  width: var(--px-8);
  height: var(--px-8);
  flex-shrink: 0;
  border-radius: 50%;
  border: var(--size-stroke-base) solid var(--app-live);
  background: var(--card-bg);
  animation: kpiLivePulse 1.5s ease-in-out infinite;
}

@keyframes kpiLivePulse {
  0%,
  100% {
    box-shadow: 0 0 0 0 var(--kpi-live-pulse);
  }
  50% {
    box-shadow: 0 0 0 5px var(--kpi-live-pulse-fade);
  }
}

.kpi-card__stat {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--app-space-xs);
  text-align: center;
  padding: 0 var(--app-space-xs);
}

.kpi-card--entry .kpi-card__value,
.kpi-card--entry .kpi-card__stat :deep(strong) {
  display: block;
  font-family: var(--app-font-card-number);
  font-size: var(--app-size-42);
  font-weight: var(--app-font-weight-bold);
  letter-spacing: var(--tracking-tighter);
  line-height: var(--app-line-height-flat);

  background-image: linear-gradient(
    90deg,
    color-mix(in srgb, var(--kpi-accent) 48%, var(--ink)) 0%,
    color-mix(in srgb, var(--kpi-accent) 30%, var(--ink)) 100%
  );
  -webkit-background-clip: text;
  background-clip: text;
  color: color-mix(in srgb, var(--kpi-accent) 30%, var(--ink));
  -webkit-text-fill-color: transparent;
}

.kpi-card__stat :deep(small) {
  font-size: var(--app-size-sm);
  font-weight: var(--app-font-weight-bold);
  color: var(--app-status-success-text);
}

@media (prefers-reduced-motion: reduce) {
  .kpi-card {
    transform: none;
    transition: none;
  }
  .kpi-card.is-clickable:hover {
    transform: none;
  }
  .kpi-card__live {
    animation: none;
  }
}
</style>
