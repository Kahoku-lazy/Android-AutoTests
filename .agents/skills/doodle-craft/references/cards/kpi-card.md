# 指标卡 `.kpi-card`

一句话：一个数字撑起一张卡，靠渐变数字 + 三阶硬影 + `2px` 纸角识别；同一套基座撑两种形体——kpi（一个数字 + 一个标签）与 entry（图标 + 标题 + 数字 + 一句说明）。

## 结构
- kpi 形体：`.kpi-card--kpi` → `.kpi-card__shape`（形状块，`22×22`）→ `.kpi-card__label`（16px 标签）→ `.kpi-card__value`（32px 数字）
- entry 形体：`.kpi-card--entry` → `.kpi-card__pin`（`12×12` 图钉）→ `.kpi-card__head`（`.kpi-card__icon` + `.kpi-card__title`）→ `.kpi-card__stat`（`.kpi-card__value` + `.kpi-card__desc`）

## 尺寸与取值
| 维度 | 取值 |
| --- | --- |
| 外框 | `2.5px solid color-mix(in srgb, var(--kpi-accent, #f7c948) 42%, #f3efe2)`；卡底 `var(--card-bg, #f7f3e8)` |
| 圆角 / 硬影 | 圆角 `2px`；三阶硬影 `4px 4px 0 0`（`42%`）/ `8px 8px 0 0`（`20%`）/ `12px 12px 0 0`（`8%`），模糊半径恒为 `0`，色源同一支彩笔与纸色 `#f3efe2` 混 |
| 内距 / 最小高 | kpi 形体 `padding: 16px 24px 8px`、`min-width: 120px`；entry 形体 `padding: 14px 12px 10px`、`min-height: 142px`、`width: 100%` |
| 倾斜 | `-0.8deg`，hover 不回正、不改影 |
| 图钉（entry） | `12×12`，`top: -7px`、`left: 50%`、`translateX(-50%)`；`2px solid #1e1e24`，圆角 `50%`，底色跟 `--kpi-accent`，硬影 `1px 2px 0 0 rgba(30, 30, 36, 0.12)` |
| 形状块（kpi） | `22×22`，`margin: 0 auto 10px`，`2px solid var(--kpi-shape-border, #f7f3e8)`；内芯 `6×6` 圆角 `1px` |
| 大数字 | `32px` / 800，行高 `1.1`；`90deg` 渐变文字（`accent 48% + #1e1e24` → `accent 30% + #1e1e24`），`background-clip: text` |
| 标签 / 说明 | 标签 `16px` / 700、字距 `0.04em`、色 `#1e1e24`；说明 `14px` / 600、行高 `1.4`、色 `#6f6b78` |
| 图标 / 标题（entry） | 图标 `26×26`、`2px` 墨框、圆角 `2px`、底色跟 accent、硬影 `2px 2px 0 0 rgba(30, 30, 36, 0.1)`，内联 svg `14×14`；标题 `16px` / 800、行高 `1.25`、单行省略 |
| 字体 | 标题 / 标签 16px 用 `"App Hand", "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif`；大数字用 `"App Num", "App Sans", "PingFang SC", sans-serif`；说明用正文同字体 |

## 样式
```css
.kpi-card {
  --accent: var(--kpi-accent, #f7c948);
  position: relative;
  box-sizing: border-box;
  background: var(--card-bg, #f7f3e8);
  border: 2.5px solid color-mix(in srgb, var(--accent) 42%, #f3efe2);
  border-radius: 2px;
  box-shadow:
    4px 4px 0 0 color-mix(in srgb, var(--accent) 42%, #f3efe2),
    8px 8px 0 0 color-mix(in srgb, var(--accent) 20%, #f3efe2),
    12px 12px 0 0 color-mix(in srgb, var(--accent) 8%, #f3efe2);
  transform: rotate(-0.8deg);
}
.kpi-card--kpi {
  min-width: 120px;
  padding: 16px 24px 8px;
  text-align: center;
}
.kpi-card__shape {
  width: 22px;
  height: 22px;
  margin: 0 auto 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--accent);
  border: 2px solid var(--kpi-shape-border, #f7f3e8);
}
.kpi-card__shape--square {
  border-radius: 2px;
}
.kpi-card__shape--diamond {
  transform: rotate(45deg);
}
.kpi-card__shape--circle {
  border-radius: 50%;
}
.kpi-card__shape--triangle {
  width: 24px;
  height: 20px;
  border: 0;
  clip-path: polygon(50% 0%, 0% 100%, 100% 100%);
}
.kpi-card__shape-inner {
  width: 6px;
  height: 6px;
  background: var(--card-bg, #f7f3e8);
  border-radius: 1px;
}
.kpi-card__shape--triangle .kpi-card__shape-inner {
  width: 5px;
  height: 5px;
  margin-top: 4px;
}
.kpi-card__shape--circle .kpi-card__shape-inner {
  display: none;
}
.kpi-card__label {
  margin-bottom: 2px;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0.04em;
  color: #1e1e24;
}
.kpi-card__value {
  font-size: 32px;
  font-weight: 800;
  line-height: 1.1;
  background-image: linear-gradient(
    90deg,
    color-mix(in srgb, var(--accent) 48%, #1e1e24) 0%,
    color-mix(in srgb, var(--accent) 30%, #1e1e24) 100%
  );
  -webkit-background-clip: text;
  background-clip: text;
  color: color-mix(in srgb, var(--accent) 30%, #1e1e24);
  -webkit-text-fill-color: transparent;
}
.kpi-card--entry {
  display: flex;
  flex-direction: column;
  width: 100%;
  min-height: 142px;
  padding: 14px 12px 10px;
}
.kpi-card__pin {
  position: absolute;
  top: -7px;
  left: 50%;
  width: 12px;
  height: 12px;
  border: 2px solid #1e1e24;
  border-radius: 50%;
  background: var(--accent);
  box-shadow: 1px 2px 0 0 rgba(30, 30, 36, 0.12);
  transform: translateX(-50%);
}
.kpi-card__head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  min-width: 0;
}
.kpi-card__icon {
  width: 26px;
  height: 26px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border: 2px solid #1e1e24;
  border-radius: 2px;
  background: var(--accent);
  box-shadow: 2px 2px 0 0 rgba(30, 30, 36, 0.1);
}
.kpi-card__icon svg {
  width: 14px;
  height: 14px;
}
.kpi-card__title {
  flex: 1;
  min-width: 0;
  font-size: 16px;
  font-weight: 800;
  line-height: 1.25;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
.kpi-card__stat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  padding: 0 4px;
  text-align: center;
}
.kpi-card--entry .kpi-card__value {
  display: block;
  letter-spacing: -0.03em;
  line-height: 1;
}
.kpi-card__desc {
  font-size: 14px;
  font-weight: 600;
  line-height: 1.4;
  color: #6f6b78;
}
```

## 变体
- kpi 形体（三阶硬影便签卡）：居中、`min-width: 120px`、`padding: 16px 24px 8px`，一排放 3–4 个，要"贴成一片"的厚度感；标签色钉死 `#1e1e24`。
- 形状四选一：方形（`2px` 圆角）/ 菱形（`rotate(45deg)`）/ 圆形（`border-radius: 50%`，内芯 `display: none`）/ 三角形（`24×20`，`clip-path: polygon(50% 0%, 0% 100%, 100% 100%)`，无描边，内芯 `5×5` 且 `margin-top: 4px`）。
- entry 形体（图钉入口卡）：`display: flex; flex-direction: column`、`min-height: 142px`、`padding: 14px 12px 10px`；图钉跨在顶边；数字 `letter-spacing: -0.03em`、行高 `1`；说明只留一行。
- 数字渐变叠加：entry 里的 `.kpi-card__value` 与 kpi 形体共用渐变文字，背景被裁到文字上，不铺满整块。
- 换色：`--kpi-accent` 默认 `#f7c948`，描边、三阶硬影、形状块、图标底、图钉、数字渐变全部跟着走；形状块描边纸色用 `--kpi-shape-border`（默认 `#f7f3e8`）。
- 用法边界：kpi 形体给一排 3–4 个单数字；entry 给网格里的入口 / 汇总位，说明只留一行，两行以上正文不要用 entry。

## 变体：flat 白底小影

`KpiCard` 传 `skin="flat"` 时切换；当前只有 BUG 单管理试点。

| 维度 | 常规 | flat |
| --- | --- | --- |
| 卡底 | 纸色 `var(--comp-card-bg)` | 纯白 `var(--comp-kpi-flat-bg)` |
| 硬影 | 三阶 `4/8/12px`（42%/20%/8%） | 单阶 `3px 3px 0 0`，accent 混 `38%` |
| hover 影 | 三阶 `5/9/13px` | 单阶 `4px 4px 0 0` |
| 描边 / 圆角 / 倾斜 / 形状块 / 数字渐变 | — | 与常规一致，不跟着变 |

识别点仍是那道 `2.5px` 彩边；收掉的是「厚度」，不是「颜色」。

## 交互与可达性
- 卡片本体不做 hover 位移、不加过渡；倾斜 `-0.8deg` 是静息值。
- entry 卡当入口用时必须键盘可达：`outline: 2px solid #f7c948; outline-offset: 2px`，不许 `outline: none`。
- 图钉与形状块是装饰：图钉 `pointer-events: none`，两者都标记 `aria-hidden="true"`。
- `transform` 只是静息倾斜，没有过渡与动效，`prefers-reduced-motion: reduce` 下无需额外降级。
- `:active` / `:disabled` 没有单独样式；可点时按下归零（不再位移）。
