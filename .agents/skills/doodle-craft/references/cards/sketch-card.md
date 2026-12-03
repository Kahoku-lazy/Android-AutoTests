# 撕纸卡 `.sketch-card`

一句话：一张纸片一条入口的资源卡；靠墨色描边 + 单角纸角 + 4px 硬影 + `-1.2deg` 微倾识别。

## 结构
- `.sketch-card`：卡片本体，`min-height: 168px`，`padding: 16px 16px 28px`
- `.sketch-card__icon`：`34×34` 图标块，`2.5px` 墨框，底色跟调用方色走
- `.sketch-card__title`：标题一行，16px
- `.sketch-card__desc`：描述两行封顶（`-webkit-line-clamp: 2`）
- `.sketch-card__pg`：右下角计数，12px
- `.sketch-card__kill`：右上角删除键，`26×22`

## 尺寸与取值
| 维度 | 取值 |
| --- | --- |
| 外框 | `1px solid #1e1e24`；卡底 `var(--card-bg, #f7f3e8)`（入口用法写死 `#f7f3e8`） |
| 圆角 / 硬影 | 圆角 `2px`（纸角）；硬影 `4px 4px 0 0 var(--card-accent, #f7c948)`，hover / focus 加一档到 `5px 5px` |
| 内距 / 最小高 | `padding: 16px 16px 28px`；`min-height: 168px` |
| 倾斜 | `-1.2deg`；hover / `:focus-visible` 回 `0deg` 并抬 `translate(-1px, -1px)` |
| 图标块 | `34×34`，`margin-bottom: 10px`，`2.5px solid #1e1e24`，底色 `var(--card-accent, #f7c948)`；内联 svg `16×16` |
| 标题 / 描述 | 标题 16px / 800、字距 `-0.02em`、`margin: 0 0 6px`；描述 14px、行高 `1.4`、`opacity: 0.88`，两行截断 |
| 计数 / 删除键 | 计数 12px / 700、`opacity: 0.45`、`right: 12px` / `bottom: 10px`；删除键 `26×22`、`1px` 墨框、12px / 800、`opacity: 0.45`、`top: 8px` / `right: 8px` |
| 字体 | 标题 16px 用 `"App Hand", "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif`；描述与计数用正文同字体 `"App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif` |

## 样式
```css
.sketch-card {
  position: relative;
  box-sizing: border-box;
  min-height: 168px;
  padding: 16px 16px 28px;
  background: var(--card-bg, #f7f3e8);
  border: 1px solid #1e1e24;
  border-radius: 2px;
  box-shadow: 4px 4px 0 0 var(--card-accent, #f7c948);
  transform: rotate(-1.2deg);
}
.sketch-card:hover,
.sketch-card:focus-visible {
  transform: rotate(0deg) translate(-1px, -1px);
  box-shadow: 5px 5px 0 0 var(--card-accent, #f7c948);
}
.sketch-card--entry {
  --card-accent: var(--sketch-accent, #f7c948);
}
.sketch-card__icon {
  width: 34px;
  height: 34px;
  margin-bottom: 10px;
  display: grid;
  place-items: center;
  border: 2.5px solid #1e1e24;
  background: var(--card-accent, #f7c948);
}
.sketch-card__icon svg {
  width: 16px;
  height: 16px;
}
.sketch-card__title {
  margin: 0 0 6px;
  font-size: 16px;
  font-weight: 800;
  letter-spacing: -0.02em;
}
.sketch-card__desc {
  margin: 0;
  font-size: 14px;
  line-height: 1.4;
  opacity: 0.88;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}
.sketch-card__pg {
  position: absolute;
  right: 12px;
  bottom: 10px;
  font-size: 12px;
  font-weight: 700;
  opacity: 0.45;
}
.sketch-card__kill {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 26px;
  height: 22px;
  display: grid;
  place-items: center;
  padding: 0;
  border: 1px solid #1e1e24;
  background: transparent;
  font-size: 12px;
  font-weight: 800;
  opacity: 0.45;
  cursor: pointer;
}
.sketch-card__kill:hover {
  background: #f56b6a;
  color: #fff;
  opacity: 1;
}
```

## 变体
- 基座用法（资源卡）：底色从 `--card-bg` 取（默认 `#f7f3e8`），硬影与图标底色从 `--card-accent` 取（默认 `#f7c948`）。
- 入口用法（撕纸入口卡）：颜色改由 `--sketch-accent` 传入（默认同为 `#f7c948`），`.sketch-card--entry` 把它接进 `--card-accent`；右下计数与右上删除键同时用上，一卡一条入口。
- 无删除键 / 无计数：只留图标 + 标题 + 两行描述，`min-height: 168px` 与 `padding: 16px 16px 28px` 保持不变。
- 删除键状态：静息 `opacity: 0.45`、透明底、`1px` 墨框；hover 底 `#f56b6a`、字 `#fff`、`opacity: 1`。
- 倾斜：固定 `-1.2deg`，卡族的 `-0.8° / 0.6° / -0.3°` 轮转不套在撕纸卡上；hover 与 `:focus-visible` 都回 `0deg`。
- 用法边界：入口网格用它；数据卡不要用（撕纸卡读起来像"资源 / 目录"）。

## 交互与可达性
- hover 与 `:focus-visible` 共用一条规则：回正 + `translate(-1px, -1px)` + 硬影从 `4px 4px` 加到 `5px 5px`，没有过渡，瞬时切换。
- 卡片可点时补 `outline: 2px solid #f7c948; outline-offset: 2px`，不许 `outline: none`。
- 删除键是图标按钮：给 `aria-label`，删除前二次确认，不用 `window.confirm`。
- `prefers-reduced-motion: reduce` 下取消位移，只保留硬影变化。
- 按下（`:active`）时位移归零，不再抬起；没有 `:disabled` 态；删除键是唯一带 `:hover` 的子件。
