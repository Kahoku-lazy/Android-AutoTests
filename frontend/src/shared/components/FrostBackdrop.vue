<template>
  <div class="frost-backdrop" aria-hidden="true">
    <svg
      class="frost-backdrop__sky"
      viewBox="0 0 1600 900"
      preserveAspectRatio="xMidYMid slice"
      focusable="false"
    >
      <defs>
        <g id="frost-flake-arm">
          <path d="M0 0V-29" />
          <path d="M0-11L-5.4-16.4M0-11L5.4-16.4" />
          <path d="M0-18L-8-24M0-18L8-24" />
          <path d="M0-24L-3.2-27.2M0-24L3.2-27.2" />
        </g>
        <g id="frost-flake" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">
          <g stroke-width="1.45">
            <use href="#frost-flake-arm" />
            <use href="#frost-flake-arm" transform="rotate(60)" />
            <use href="#frost-flake-arm" transform="rotate(120)" />
            <use href="#frost-flake-arm" transform="rotate(180)" />
            <use href="#frost-flake-arm" transform="rotate(240)" />
            <use href="#frost-flake-arm" transform="rotate(300)" />
          </g>
          <path d="M0-4L4 0L0 4L-4 0Z" fill="currentColor" fill-opacity=".28" stroke-width="1" />
          <circle r="1.15" fill="currentColor" stroke="none" />
        </g>
        <g id="frost-spark">
          <path
            d="M0-10C1.1-3.6 3.6-1.1 10 0C3.6 1.1 1.1 3.6 0 10C-1.1 3.6-3.6 1.1-10 0C-3.6-1.1-1.1-3.6 0-10Z"
          />
        </g>
        <linearGradient id="frost-aurora-silk" x1="0" y1="0" x2="1600" y2="0" gradientUnits="userSpaceOnUse">
          <stop offset="0" style="stop-color: var(--color-cyan-97-s100-fill-ui)" stop-opacity="0" />
          <stop offset=".2" style="stop-color: var(--color-cyan-85-s100-fill-ui)" stop-opacity=".66" />
          <stop offset=".47" style="stop-color: var(--color-white-100-s00-fill-ui)" stop-opacity=".94" />
          <stop offset=".68" style="stop-color: var(--color-blue-88-s100-fill-ui)" stop-opacity=".62" />
          <stop offset="1" style="stop-color: var(--color-indigo-89-s100-fill-ui)" stop-opacity="0" />
        </linearGradient>
        <linearGradient id="frost-aurora-silk-2" x1="0" y1="0" x2="1600" y2="0" gradientUnits="userSpaceOnUse">
          <stop offset="0" style="stop-color: var(--color-blue-91-s100-fill-ui)" stop-opacity="0" />
          <stop offset=".28" style="stop-color: var(--color-blue-85-s100-fill-ui)" stop-opacity=".52" />
          <stop offset=".54" style="stop-color: var(--color-white-100-s00-fill-ui)" stop-opacity=".78" />
          <stop offset=".8" style="stop-color: var(--color-blue-78-s100-fill-ui)" stop-opacity=".42" />
          <stop offset="1" style="stop-color: var(--color-blue-78-s100-fill-ui)" stop-opacity="0" />
        </linearGradient>
        <radialGradient id="frost-mist" cx="50%" cy="50%" r="50%">
          <stop offset="0" style="stop-color: var(--color-blue-96-s100-fill-ui)" stop-opacity=".85" />
          <stop offset=".62" style="stop-color: var(--color-blue-94-s100-fill-ui)" stop-opacity=".4" />
          <stop offset="1" style="stop-color: var(--color-blue-94-s100-fill-ui)" stop-opacity="0" />
        </radialGradient>
        <filter id="frost-aurora-blur" x="-20%" y="-30%" width="140%" height="160%">
          <feGaussianBlur stdDeviation="19" />
        </filter>
        <filter id="frost-fine-glow" x="-10%" y="-20%" width="120%" height="140%">
          <feGaussianBlur stdDeviation="1.6" result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
        <filter id="frost-grain" x="0" y="0" width="100%" height="100%">
          <feTurbulence
            type="fractalNoise"
            baseFrequency=".78"
            numOctaves="3"
            seed="17"
            stitchTiles="stitch"
          />
          <feColorMatrix type="saturate" values="0" />
          <feComponentTransfer>
            <feFuncA type="table" tableValues="0 .75" />
          </feComponentTransfer>
        </filter>
        <pattern id="frost-snow-dust" width="230" height="230" patternUnits="userSpaceOnUse">
          <g fill="currentColor">
            <circle cx="24" cy="33" r="1.15" opacity=".8" />
            <circle cx="94" cy="78" r=".8" opacity=".7" />
            <circle cx="163" cy="28" r="1.45" opacity=".75" />
            <circle cx="207" cy="112" r=".9" opacity=".6" />
            <circle cx="54" cy="148" r=".8" opacity=".8" />
            <circle cx="139" cy="187" r="1.1" opacity=".7" />
            <circle cx="212" cy="202" r="1.5" opacity=".55" />
            <circle cx="106" cy="22" r=".45" opacity=".7" />
            <use href="#frost-spark" transform="translate(59 100) scale(.52)" opacity=".8" />
            <use href="#frost-spark" transform="translate(193 157) scale(.38)" opacity=".7" />
          </g>
          <g
            fill="none"
            stroke="currentColor"
            stroke-linecap="round"
            stroke-width=".75"
            opacity=".82"
          >
            <path d="M112 64v10M107 69h10M111 65l2 2M113 65l-2 2" />
            <path d="M30 196l3 3M30 199l3-3" />
            <path d="M175 66l4 4M175 70l4-4" />
          </g>
        </pattern>
        <pattern id="frost-lattice" width="98" height="98" patternUnits="userSpaceOnUse">
          <g fill="none" stroke="var(--frost-lattice-line)" stroke-width=".65">
            <path d="M49 5L93 49L49 93L5 49Z" opacity=".52" />
            <path d="M49 21L77 49L49 77L21 49Z" opacity=".35" />
            <path d="M49 35V63M35 49H63" opacity=".3" />
            <path d="M49 5V14M49 84V93M5 49H14M84 49H93" opacity=".44" />
            <path d="M17 17l6 6M23 17l-6 6M75 75l6 6M81 75l-6 6" opacity=".38" />
            <path d="M79 17l-5 5M84 20l-2 2M19 76l5 5M15 78l2 2" opacity=".36" />
          </g>
          <g fill="currentColor">
            <circle cx="49" cy="49" r="1.35" opacity=".95" />
            <circle cx="0" cy="49" r="1" opacity=".8" />
            <circle cx="98" cy="49" r="1" opacity=".8" />
            <circle cx="49" cy="0" r="1" opacity=".8" />
            <circle cx="49" cy="98" r="1" opacity=".8" />
            <circle cx="14" cy="14" r=".9" opacity=".9" />
            <circle cx="84" cy="84" r=".9" opacity=".9" />
          </g>
          <g fill="var(--frost-lattice-line)" opacity=".8">
            <path d="M26 12l2.2 2.2L26 16.4l-2.2-2.2Z" />
            <path d="M72 86l2.2 2.2L72 90.4l-2.2-2.2Z" />
            <path d="M86 34l1.5 1.5L86 37l-1.5-1.5Z" />
          </g>
        </pattern>
        <pattern id="frost-hair" width="420" height="420" patternUnits="userSpaceOnUse">
          <g fill="none" stroke="currentColor" stroke-linecap="round">
            <path
              d="M24 44C82 38 112 82 164 58C198 42 208 14 258 22"
              stroke-width="1.05"
              opacity=".44"
            />
            <path
              d="M164 58C140 84 108 92 94 126C84 150 98 168 120 166C142 164 150 140 130 132C114 126 104 142 116 150"
              stroke-width=".85"
              opacity=".36"
            />
            <path
              d="M258 22C284 28 306 50 312 78M234 18C250 8 274 12 288 20M280 60C286 46 300 42 310 46"
              stroke-width=".8"
              opacity=".34"
            />
            <path
              d="M24 278C60 262 86 278 116 256C142 238 172 230 204 244"
              stroke-width=".8"
              opacity=".28"
            />
            <path
              d="M320 310C344 286 372 282 396 292M332 330C356 316 378 316 398 324"
              stroke-width=".7"
              opacity=".25"
            />
          </g>
          <g fill="currentColor" opacity=".58">
            <circle cx="210" cy="96" r="1.3" />
            <circle cx="240" cy="110" r=".8" />
            <circle cx="188" cy="160" r=".9" />
          </g>
        </pattern>
      </defs>

      <g fill="none" filter="url(#frost-aurora-blur)" stroke-linecap="round">
        <path
          d="M-180 150C170 360 380-30 770 142S1260 348 1780 92"
          stroke="url(#frost-aurora-silk)"
          stroke-width="116"
          opacity=".58"
        />
        <path
          d="M-100 234C290 106 510 278 850 165S1320 96 1720 276"
          stroke="url(#frost-aurora-silk-2)"
          stroke-width="54"
          opacity=".36"
        />
        <path
          d="M-150 826C250 664 500 832 870 744S1370 652 1750 790"
          stroke="url(#frost-aurora-silk)"
          stroke-width="92"
          opacity=".32"
        />
      </g>
      <g fill="none" filter="url(#frost-fine-glow)" stroke-linecap="round">
        <path
          d="M-90 280C222 62 414 364 746 192S1234 44 1718 188"
          stroke="currentColor"
          stroke-width="2.1"
          opacity=".72"
        />
        <path
          d="M-40 316C280 114 474 376 792 234S1254 106 1700 232"
          stroke="var(--color-blue-88-s100-fill-ui)"
          stroke-width="1"
          opacity=".84"
        />
        <path
          d="M76 408C154 302 248 290 332 340M136 418C208 338 288 342 374 420"
          stroke="currentColor"
          stroke-width="1.1"
          opacity=".58"
        />
        <path
          d="M1108 324C1238 248 1396 252 1532 306M1184 340C1280 286 1388 294 1486 332"
          stroke="currentColor"
          stroke-width="1.15"
          opacity=".56"
        />
        <path
          d="M104 796C270 744 404 758 530 794M1152 768C1300 726 1436 740 1576 788"
          stroke="var(--color-blue-88-s100-fill-ui)"
          stroke-width="1.25"
          opacity=".56"
        />
      </g>
      <rect width="1600" height="900" fill="url(#frost-hair)" opacity=".72" />
      <ellipse cx="800" cy="930" rx="880" ry="260" fill="url(#frost-mist)" opacity=".58" />
      <g fill="currentColor">
        <use href="#frost-spark" transform="translate(706 78) scale(.95)" opacity=".96" />
        <use href="#frost-spark" transform="translate(660 116) scale(.34)" opacity=".82" />
        <use href="#frost-spark" transform="translate(752 120) scale(.28)" opacity=".76" />
        <use href="#frost-spark" transform="translate(805 94) scale(.24)" opacity=".8" />
        <use href="#frost-spark" transform="translate(630 62) scale(.24)" opacity=".66" />
        <use href="#frost-spark" transform="translate(1142 120) scale(.48)" opacity=".86" />
        <use href="#frost-spark" transform="translate(1186 84) scale(.22)" opacity=".76" />
        <use href="#frost-spark" transform="translate(1084 86) scale(.2)" opacity=".66" />
      </g>
      <rect width="1600" height="900" fill="url(#frost-snow-dust)" />
      <g fill="none" stroke="currentColor" opacity=".3">
        <use href="#frost-flake" transform="translate(1418 122) scale(4.6) rotate(12)" />
        <use href="#frost-flake" transform="translate(112 668) scale(2.55) rotate(-13)" />
        <use href="#frost-flake" transform="translate(1508 728) scale(2.2) rotate(24)" />
        <use href="#frost-flake" transform="translate(250 116) scale(1.45) rotate(22)" />
      </g>
      <rect
        width="1600"
        height="900"
        filter="url(#frost-grain)"
        opacity=".38"
        style="mix-blend-mode: soft-light"
      />
    </svg>
  </div>
</template>

<style scoped>
.frost-backdrop {
  position: absolute;
  z-index: 0;
  inset: 0;
  overflow: hidden;
  color: var(--color-white-100-s00-fill-ui);
  background: var(--frost-sky-wash);
  pointer-events: none;
}

.frost-backdrop::after {
  position: absolute;
  inset: 0;
  background: var(--frost-sky-vignette);
  content: "";
  pointer-events: none;
}

.frost-backdrop__sky {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}
</style>
