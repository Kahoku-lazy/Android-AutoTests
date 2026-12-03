# 便签卡等宽动作键 `.sop-card__action`

一句话：便签卡底部那一排三块等尺寸的小动作——`26px` 高、`1px` 淡墨框、`5px` 圆角、静息无影；两块可点（配置天蓝 / 任务紫），第三块是无文字无交互的占位块，只负责把这一排补满。

## 结构

- `.sop-card__trail`（动作行：`flex`、垂直居中、`gap: 8px`、`margin-top: 16px`）› 2 枚 `button.sop-card__action` + 1 枚 `div.sop-card__block`
- 可点块变体：`--config` / `--task`；基类是无变体的 `#f3efe2` 纸底
- 占位块 `.sop-card__block` 与动作键共用同一个几何选择器（`.sop-card__action, .sop-card__block`），保证三块完全同尺寸；占位块无文字、`pointer-events: none`、`aria-hidden`
- 三块里都不放图标：这一排只承担「等宽的三个动作位」

## 尺寸与取值

| 维度 | 取值 |
|---|---|
| 高度 / 内边距 | `height: 26px` / `padding: 0 8px`；`min-width: 56px` |
| 圆角 / 边框 | 圆角 `5px`；框 `1px solid color-mix(in srgb, #1e1e24 22%, transparent)` |
| 字号 / 字重 | `12px` / `800`，行高 `1.25` |
| 三块对齐 | `display: inline-flex` + `flex: none` + `align-items: center` + `justify-content: center` |
| 动作行 | `gap: 8px` · `margin-top: 16px` · 垂直居中 |
| 默认态（动作键） | 底 `#f3efe2` · 字 `#1e1e24` · 无硬影 |
| hover | `transform: translate(-1px, -1px)` + 影 `2px 2px 0 0 color-mix(in srgb, #1e1e24 20%, transparent)` |
| active | 不另设一档：`:active` 仍匹配 hover 外观（位移 `translate(-1px, -1px)` + 同一条 `2px 2px` 淡墨影） |
| 焦点 | `outline: 2px solid #f7c948` + `outline-offset: 2px`（卡族统一焦点语言） |
| 占位块 | 框 `transparent` · 底 `color-mix(in srgb, var(--assistant-marker, #1f7a6a) 30%, #f3efe2)` · `pointer-events: none` |

## 样式

```css
.sop-card__trail {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 16px;
}
.sop-card__action,
.sop-card__block {
  display: inline-flex;
  flex: none;
  align-items: center;
  justify-content: center;
  min-width: 56px;
  height: 26px;
  padding: 0 8px;
  border: 1px solid color-mix(in srgb, #1e1e24 22%, transparent);
  border-radius: 5px;
  color: #1e1e24;
  font-size: 12px;
  font-weight: 800;
  line-height: 1.25;
}
.sop-card__action {
  background: #f3efe2;
  cursor: pointer;
}
.sop-card__action--config {
  background: linear-gradient(
    180deg,
    color-mix(in srgb, #89cff0 20%, #f3efe2),
    color-mix(in srgb, #89cff0 5%, #f3efe2)
  );
}
.sop-card__action--task {
  background: linear-gradient(
    180deg,
    color-mix(in srgb, #a78bfa 20%, #f3efe2),
    color-mix(in srgb, #a78bfa 5%, #f3efe2)
  );
}
.sop-card__action:hover {
  transform: translate(-1px, -1px);
  box-shadow: 2px 2px 0 0 color-mix(in srgb, #1e1e24 20%, transparent);
}
.sop-card__action:focus-visible {
  outline: 2px solid #f7c948;
  outline-offset: 2px;
}
.sop-card__block {
  border-color: transparent;
  background: color-mix(in srgb, var(--assistant-marker, #1f7a6a) 30%, #f3efe2);
  pointer-events: none;
}
```

## 变体

- `--config`（配置）：底 `linear-gradient(180deg, color-mix(in srgb, #89cff0 20%, #f3efe2), color-mix(in srgb, #89cff0 5%, #f3efe2))`——天蓝 `20% → 5%`
- `--task`（任务）：同上两档比例，色相换紫 `#a78bfa`
- 基类（无变体）：底 `#f3efe2`，只挂淡墨框与墨字
- 第三块占位 `.sop-card__block`：框 `transparent`、底 = 身份色 `30%` 混纸色（默认身份色 `#1f7a6a`），无文字、无交互、`aria-hidden`
- 尺寸变体：无——三块必须同宽同高，`min-width: 56px` + `height: 26px` 不许按文字长度改

## 约束

- 一排必须三块同尺寸：宽度由 `min-width: 56px` 兜住，不随文案长短变形
- 第三块不许放假文字、不许挂点击、不许放图标：它只是把这一排补满的占位
- 静息态不许挂 `2px` 墨框 + `2px` 黑影（会把便签读成「卡里放三个按钮」）；影只在 hover 出现一档
- 淡墨框用 `1px` 22% 墨（不是实墨框），圆角 `5px`，与卡内其它 2px 墨框控件区分开
- 身份色只由调用方传入 `var(--assistant-marker, #1f7a6a)`，不在占位块上写死色值
- 动作键的文案要短到能在 `56px` 里放下；放不下就换卡型，不靠加大按钮解决
- 键盘焦点不许 `outline: none`
