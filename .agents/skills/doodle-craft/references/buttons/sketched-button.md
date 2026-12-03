# 手稿控件按钮 `.sketch-kit .doodle-btn`

一句话：手稿皮肤下的按钮——虚线描边的纸片，不给硬影；只有填充态（Highlight 黄、Teal 青）保留实线墨框 + 硬影，用来在整块手稿语境的表单里标出主行动。

## 结构

- 作用域容器 `.sketch-kit` › `button.doodle-btn`（组件仍是 `DoodleBtn`，套皮肤不新增按钮组件）
- 态由类承担：`paper`（默认）/ `doodle-btn--danger` / `doodle-btn--yellow` / `doodle-btn--teal`；表单主行动追加 `class="doodle-btn--save"`
- 子元素 = 图标 + 文字（`gap: 6px`，居中）；label 行里的小动作按钮是同一个类，只压尺寸
- 皮肤靠后代选择器命中（`.sketch-kit .doodle-btn`），所以 `.sketch-kit` 必须挂在祖先上

## 尺寸与取值

共用几何：

| 维度 | 取值 |
|---|---|
| 高度 / 内边距 | `min-height: 34px` / `padding: 0 16px`；label 行内的小动作按钮压到 `28px` |
| 圆角 / 边框 | 圆角 `3px`；描边态 `1.5px dashed`，填充态 `2.5px solid #1e1e24` |
| 字号 / 字重 | `20px` / `800`；label 行内的小动作按钮 `12px` |
| 换行 | `white-space: nowrap`（按钮文字不折行） |
| 过渡 | `background-color` / `border-color` 各 `0.12s cubic-bezier(0.25, 0.1, 0.25, 1)` |
| 焦点 `:focus-visible` | `outline: 2px solid #f7c948` + `outline-offset: 2px`（全 kit 同一套焦点语言） |

六态（Primary / Danger / Highlight / Commit / Disabled / Teal）：

| 态 | 取值 |
|---|---|
| Primary（`paper`，次级 / 中性动作：取消、加载、添加一行） | 框 `1.5px dashed color-mix(in srgb, #1e1e24 62%, transparent)` · 底 `#f7f3e8` · 字 `#1e1e24` · 无影 |
| Danger（`danger`，破坏性动作：删除行） | 框 `1.5px dashed color-mix(in srgb, #b23838 72%, transparent)` · 字 `#b23838` · 底 `#f7f3e8` · 无影 |
| Highlight（`yellow`，主行动：保存） | 框 `2.5px solid #1e1e24` · 底 `#f7c948` · 字 `#1e1e24` · 硬影 `3px 3px 0 0 #1e1e24` |
| Commit（表单主行动，任意 tone + `class="doodle-btn--save"`） | 与 Primary 同几何：框 `1.5px dashed color-mix(in srgb, #1e1e24 62%, transparent)` · 无影 · 字 `#1e1e24`；底 = 绿色渐变 `linear-gradient(180deg, color-mix(in srgb, #6bcb77 85%, #2d7a31), color-mix(in srgb, #6bcb77 45%, #f7f3e8))` |
| Disabled（不可用，任意 tone + `disabled`） | 框 `1.5px dashed color-mix(in srgb, #1e1e24 18%, transparent)` · 底 `#f3efe2` · 字 `#6b6b74` · 无影 |
| Teal（`teal`，校验 / 查看类动作） | 框 `2.5px solid #1e1e24` · 底 `#4ecdc4` · 字 `#1e1e24` · 硬影 `3px 3px 0 0 #1e1e24` |

交互分档：

| 档 | 取值 |
|---|---|
| 描边态 hover | 底 `#fcdc6b`，不位移、不加影 |
| 描边态 active | 底 `#f3efe2`，不位移、不加影 |
| 填充态 hover | `transform: translate(-1px, -1px)` + 影 `4px 4px 0 0 #1e1e24` |
| 填充态 active | `transform: translate(2px, 2px)` + 影 `1px 1px 0 0 #1e1e24` |
| Commit hover / active | `filter: brightness(1.04)` / `brightness(0.96)`，不位移、不加影 |

## 样式

```css
.sketch-kit .doodle-btn {
  min-height: 34px;
  padding: 0 16px;
  border: 1.5px dashed color-mix(in srgb, #1e1e24 62%, transparent);
  border-radius: 3px;
  background: #f7f3e8;
  color: #1e1e24;
  font-size: 20px;
  font-weight: 800;
  white-space: nowrap;
  box-shadow: none;
  transition:
    background-color 0.12s cubic-bezier(0.25, 0.1, 0.25, 1),
    border-color 0.12s cubic-bezier(0.25, 0.1, 0.25, 1);
}
.sketch-kit .doodle-btn--danger {
  border: 1.5px dashed color-mix(in srgb, #b23838 72%, transparent);
  background: #f7f3e8;
  color: #b23838;
}
.sketch-kit .doodle-btn--yellow {
  border: 2.5px solid #1e1e24;
  background: #f7c948;
  color: #1e1e24;
  box-shadow: 3px 3px 0 0 #1e1e24;
}
.sketch-kit .doodle-btn--teal {
  border: 2.5px solid #1e1e24;
  background: #4ecdc4;
  color: #1e1e24;
  box-shadow: 3px 3px 0 0 #1e1e24;
}
.sketch-kit .doodle-btn--save {
  border: 1.5px dashed color-mix(in srgb, #1e1e24 62%, transparent);
  background: linear-gradient(
    180deg,
    color-mix(in srgb, #6bcb77 85%, #2d7a31),
    color-mix(in srgb, #6bcb77 45%, #f7f3e8)
  );
  color: #1e1e24;
  box-shadow: none;
}
.sketch-kit .doodle-btn:disabled,
.sketch-kit .doodle-btn.is-disabled {
  border: 1.5px dashed color-mix(in srgb, #1e1e24 18%, transparent);
  background: #f3efe2;
  color: #6b6b74;
  box-shadow: none;
  transform: none;
  cursor: not-allowed;
}
.sketch-kit .doodle-btn--paper:hover:not(:disabled),
.sketch-kit .doodle-btn--danger:hover:not(:disabled) {
  background: #fcdc6b;
  transform: none;
  box-shadow: none;
}
.sketch-kit .doodle-btn--yellow:hover:not(:disabled),
.sketch-kit .doodle-btn--teal:hover:not(:disabled) {
  transform: translate(-1px, -1px);
  box-shadow: 4px 4px 0 0 #1e1e24;
}
.sketch-kit .doodle-btn--save:hover:not(:disabled) {
  filter: brightness(1.04);
  transform: none;
  box-shadow: none;
}
.sketch-kit .doodle-btn--paper:active:not(:disabled),
.sketch-kit .doodle-btn--danger:active:not(:disabled) {
  background: #f3efe2;
  transform: none;
  box-shadow: none;
}
.sketch-kit .doodle-btn--save:active:not(:disabled) {
  filter: brightness(0.96);
  transform: none;
  box-shadow: none;
}
.sketch-kit .doodle-btn--yellow:active:not(:disabled),
.sketch-kit .doodle-btn--teal:active:not(:disabled) {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0 0 #1e1e24;
}
.sketch-kit .doodle-btn:focus-visible {
  outline: 2px solid #f7c948;
  outline-offset: 2px;
}
```

## 变体

- Primary（`paper`）：虚线浅墨框 `62%` + 纸底 `#f7f3e8` + 墨字，无影；hover 只把底拉到 `#fcdc6b`，active 回 `#f3efe2`
- Danger（`danger`）：红虚线框 `72%` + 纸底 + 红字 `#b23838`，无影；hover / active 与 Primary 同档
- Highlight（`yellow`）：黄底 `#f7c948` + `2.5px` 实线墨框 + 硬影 `3px 3px 0 0 #1e1e24`，hover 抬到 `4px 4px`、active 压到 `1px 1px`
- Commit（`doodle-btn--save`）：与 Primary 同几何，只把底换成绿色渐变（深端 `color-mix(in srgb, #6bcb77 85%, #2d7a31)` → 淡端 `color-mix(in srgb, #6bcb77 45%, #f7f3e8)`）；hover / active 只调 `brightness`
- Disabled：灰虚线框 `18%` + 底 `#f3efe2` + 字 `#6b6b74`，无影、`transform: none`、`cursor: not-allowed`
- Teal（`teal`）：青底 `#4ecdc4` + `2.5px` 实线墨框 + 硬影 `3px 3px 0 0 #1e1e24`
- 尺寸变体：label 行内的小动作按钮压到 `28px` 高 + `12px` 字，避免把 label 行撑高

## 约束

- `.sketch-kit` 不许挂到页面根：那是全局换肤，不是用分类；只能挂在需要手稿语境的容器上
- 一个表单里不许一半虚线一半实线：要么整块用这套皮肤，要么整块不用
- 描边态必须无影——保留主线硬影会和手绘虚线不是一套语言
- 虚线只许出现在按钮描边态与输入类控件边框上；卡片、表纸、弹窗 / 抽屉外框、列表分隔、页面装饰都不许用虚线
- 不许用 `border-image` / `repeating-gradient` 画「假虚线」绕过线型规则
- 保存类按钮只许 `doodle-btn--save` 一条渐变，色相固定 `#6bcb77`，深浅只由 `85% → 45%` 两端决定；不许在渐变上再叠一层渐变或影
- 非禁用态的 danger 文字必须 `#b23838`，不许用 `#f56b6a`（在纸底上只有约 2.5:1）；禁用态文字对比度豁免
- 焦点不许省：按钮 `:focus-visible` 与输入控件的 `:focus-within` 共用同一个 `2px` outline + `2px` offset
- 手稿皮肤内不另造按钮组件，继续用 `DoodleBtn` 加 `doodle-btn--save`；主线皮肤的实线硬影规格见 [doodle-button.md](doodle-button.md)
