# 图钉与胶带

一句话：在卡片顶边钉一枚圆钉、或贴一条胶带，用"被固定在板上"的错觉替代浮层式阴影；只在需要手工感的卡上用，一卡最多一枚。

## 结构与几何

| 维度 | 取值 |
| --- | --- |
| 图钉 14px | 14×14、`top: -7px`、`left: 50%` + `translateX(-50%)`、`2px solid #1e1e24`、`border-radius: 50%`、底 = accent（默认 `#f7c948`）、硬影 `1px 2px 0 0 rgba(30, 30, 36, 0.12)` |
| 图钉 12px | 12×12，其余几何同 14px 档（`top: -7px`、2px 墨框、`translateX(-50%)`），只是底换成该卡自己的 accent |
| 图钉 12px + 纸色光晕 | 12×12、`top: -6px`、**无墨框**、`box-shadow: 0 0 0 3px #f3efe2`（纸色光晕把虚线 / 墨框断开，读作"钉在板上"） |
| 胶带 64×18 | 64×18、`rotate(-4deg)`、半透明 `color-mix(in srgb, var(--kpi-accent, #f7c948) 60%, transparent)` + `1px solid rgba(30, 30, 36, 0.3)` |
| 胶带 88×26 | 88×26、`top: -12px`、`translateX(-50%) rotate(-2deg)`、`border-radius: 2px`、无描边、半透明渐变 `42% → 14%` |
| 胶带 56×14 | 56×14、`top: -8px`、`translateX(-50%)` 且**不旋转**（0°）、实色 `color-mix(in srgb, var(--assistant-marker, #1f7a6a) 26%, #f3efe2)` + `1px solid color-mix(..., 38%, transparent)` |
| 胶带 72×16 | 72×16、`top: -8px`、`translateX(-50%) rotate(-2deg)`、实色 `#f7c948`、无描边 |
| 角度档 | 胶带只有 `-2deg` 与 `-4deg` 两档 |
| 可点性 | 全部 `pointer-events: none` + `aria-hidden` |

## 样式

```css
/* 图钉 14px：钉板卡 */
.ac-card__pin {
  position: absolute;
  top: -7px;
  left: 50%;
  width: 14px;
  height: 14px;
  border: 2px solid #1e1e24;
  border-radius: 50%;
  background: var(--card-accent, #f7c948);
  box-shadow: 1px 2px 0 0 rgba(30, 30, 36, 0.12);
  transform: translateX(-50%);
}

/* 图钉 12px：指标卡 */
.kpi-card__pin {
  position: absolute;
  top: -7px;
  left: 50%;
  width: 12px;
  height: 12px;
  border: 2px solid #1e1e24;
  border-radius: 50%;
  background: var(--kpi-accent, #f7c948);
  box-shadow: 1px 2px 0 0 rgba(30, 30, 36, 0.12);
  transform: translateX(-50%);
}

/* 图钉 12px：折角分栏卡（无独立节点，用伪元素画） */
.part-card::before {
  content: "";
  position: absolute;
  top: -7px;
  left: 50%;
  width: 12px;
  height: 12px;
  border: 2px solid #1e1e24;
  border-radius: 50%;
  background: var(--part-accent, #f7c948);
  transform: translateX(-50%);
}

/* 图钉 12px + 纸色光晕：颜料片卡 */
.assistant-card__pin {
  position: absolute;
  top: -6px;
  left: 50%;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--assistant-marker, #1f7a6a);
  box-shadow: 0 0 0 3px #f3efe2;
  transform: translateX(-50%);
}

/* 胶带 64×18：半透明、-4deg */
.kpi-card__tape {
  position: absolute;
  width: 64px;
  height: 18px;
  border: 1px solid rgba(30, 30, 36, 0.3);
  background: color-mix(in srgb, var(--kpi-accent, #f7c948) 60%, transparent);
  transform: rotate(-4deg);
}

/* 胶带 88×26：半透明渐变、-2deg */
.sop-card__tape {
  position: absolute;
  top: -12px;
  left: 50%;
  width: 88px;
  height: 26px;
  border-radius: 2px;
  background: linear-gradient(
    180deg,
    color-mix(in srgb, var(--assistant-marker, #1f7a6a) 42%, transparent) 0%,
    color-mix(in srgb, var(--assistant-marker, #1f7a6a) 14%, transparent) 100%
  );
  transform: translateX(-50%) rotate(-2deg);
}

/* 胶带 56×14：实色、0°，卡不斜胶带不斜 */
.thread-log__tape {
  position: absolute;
  top: -8px;
  left: 50%;
  width: 56px;
  height: 14px;
  border: 1px solid color-mix(in srgb, var(--assistant-marker, #1f7a6a) 38%, transparent);
  background: color-mix(in srgb, var(--assistant-marker, #1f7a6a) 26%, #f3efe2);
  transform: translateX(-50%);
}

/* 胶带 72×16：实色、-2deg */
.meeting-doodle__tape {
  position: absolute;
  top: -8px;
  left: 50%;
  width: 72px;
  height: 16px;
  background: #f7c948;
  transform: translateX(-50%) rotate(-2deg);
}

/* 统一收口：装饰只做视觉锚点，不接事件 */
.ac-card__pin,
.kpi-card__pin,
.part-card::before,
.assistant-card__pin,
.kpi-card__tape,
.sop-card__tape,
.thread-log__tape,
.meeting-doodle__tape {
  pointer-events: none;
}
```

## 规则

- 一卡最多一枚：图钉与胶带二选一，同一张卡不同时出现，也不并排贴两条胶带。
- 全部 `pointer-events: none` + `aria-hidden`：装饰只做视觉锚点，不承担点击、不进 tab 序、不被读屏念出。
- 图钉按卡分档：14px 给钉板卡（跨顶边 `top: -7px`）；12px 给指标卡、折角分栏卡、颜料片卡。
- 12px 里只有需要"钉在板上"读法时才用纸色光晕档（`top: -6px` + `0 0 0 3px #f3efe2`）；用光晕时**不加墨框**，两者同时上会把钉子读成一个按钮。
- 图钉底色跟着该卡的身份色走（accent / 身份色，默认 `#f7c948`），不做渐变、不加内圈、不改圆形。
- 图钉硬影固定 `1px 2px 0 0 rgba(30, 30, 36, 0.12)`，模糊半径恒为 `0`；纸色光晕档不叠这层硬影（`0 0 0 3px` 已占掉影位）。
- 胶带角度只有 `-2deg` 与 `-4deg` 两档；**卡本体不倾斜则胶带不许斜**（56×14 档固定 0°，配 0° 的日志卡）。
- 胶带两种质感，按卡底选：半透明（`color-mix(..., transparent)` 单色，或 `42% → 14%` 竖向渐变）看得见纸底，给白卡便签；实色（身份色 `26%` 混纸色 `#f3efe2`，或直接 `#f7c948`）要"贴牢"的规整感，给日志卡与单据卡。
- 透明度只靠 `color-mix(..., transparent)`；**禁止** `backdrop-filter`，胶带不许磨砂、不许外发光。
- 胶带宽度四档按卡宽配：56×14（窄条，一行流水）→ 64×18（指标卡）→ 72×16（单据卡）→ 88×26（便签卡）；不写第五档，不按百分比拉伸。
- 胶带骑在卡的上边框上（`top: -8px` / `-12px`），一半在卡外、一半在卡内；不许整条落在卡内，也不许离顶边浮空。
- 图钉落在顶边正中（`left: 50%` + `translateX(-50%)`），不左右偏；胶带同样居中，除非卡本身另有构图。
- 装饰层级由所在卡决定，不单独抬 `z-index`；卡需 `overflow: visible`，否则图钉与胶带会被裁掉。
- 角度与卡倾角各写各的，见 [微倾](tilt.md)；纸面气氛见 [纸面涂鸦](paper-doodles.md)。
