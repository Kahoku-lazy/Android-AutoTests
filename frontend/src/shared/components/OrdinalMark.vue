<script setup lang="ts">
import { computed, useId } from "vue"
import { ordinalDigits, ordinalNumber } from "@/shared/helpers/ordinalMark"

const props = withDefaults(
  defineProps<{
    value: number
    label?: string
  }>(),
  { label: "区块" },
)

const uid = useId()
const redId = `ord-red-${uid}`
const blueId = `ord-blue-${uid}`
const filterId = `ord-crayon-${uid}`

const digits = computed(() =>
  ordinalDigits(props.value).map((digit) => ({
    d: digit.glyph,
    transform: digit.transform,
    stroke: `url(#${digit.isRed ? redId : blueId})`,
    filter: `url(#${filterId})`,
  })),
)

const ariaLabel = computed(() => `第 ${Number(ordinalNumber(props.value))} 个${props.label}`)
</script>

<template>
  <svg class="ordinal-mark" viewBox="-2 -2 58 42" role="img" :aria-label="ariaLabel">
    <defs>
      <linearGradient :id="redId" gradientUnits="userSpaceOnUse" x1="4" y1="0" x2="24" y2="0">
        <stop offset="0" stop-color="var(--color-red-46-s52-fill-ui)" stop-opacity=".45" />
        <stop offset="1" stop-color="var(--color-red-46-s52-fill-ui)" stop-opacity=".3" />
      </linearGradient>
      <linearGradient :id="blueId" gradientUnits="userSpaceOnUse" x1="4" y1="0" x2="24" y2="0">
        <stop offset="0" stop-color="var(--color-blue-53-s53-fill-ui)" stop-opacity=".45" />
        <stop offset="1" stop-color="var(--color-blue-53-s53-fill-ui)" stop-opacity=".3" />
      </linearGradient>
      <filter :id="filterId" filterUnits="userSpaceOnUse" x="-6" y="-6" width="36" height="42">
        <feTurbulence
          type="fractalNoise"
          baseFrequency="0.82"
          numOctaves="3"
          seed="7"
          result="ord-grain"
        />
        <feDisplacementMap
          in="SourceGraphic"
          in2="ord-grain"
          scale="2.6"
          xChannelSelector="R"
          yChannelSelector="G"
        />
      </filter>
    </defs>

    <g v-for="(digit, slot) in digits" :key="slot">
      <path
        class="ordinal-soft"
        :d="digit.d"
        :transform="digit.transform"
        :stroke="digit.stroke"
        :filter="digit.filter"
      />
      <path
        class="ordinal-ink"
        :d="digit.d"
        :transform="digit.transform"
        :stroke="digit.stroke"
        :filter="digit.filter"
      />
    </g>
  </svg>
</template>

<style scoped>
.ordinal-mark {
  flex: 0 0 auto;
  display: block;
  width: auto;
  height: var(--px-30);
}

.ordinal-mark path {
  fill: none;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.ordinal-soft {
  stroke-width: 8.4;
  opacity: 0.55;
}

.ordinal-ink {
  stroke-width: 5.2;
}

@media (max-width: 900px) {
  .ordinal-mark {
    height: var(--px-26);
  }

  .ordinal-soft {
    display: none;
  }
}
</style>
