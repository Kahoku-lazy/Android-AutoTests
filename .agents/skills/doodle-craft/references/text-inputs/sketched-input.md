# 手稿输入框 `.sketch-kit` 内的 `el-input` / `el-select` / `el-textarea`

一句话：整块换成浅墨虚线的纸片输入件——`1.5px` 虚线框、圆角 `3px`、无影，聚焦时不加扩散环而是套一圈 `2px` 柠黄 outline；旁边字段标题用 `20px` 墨字、不写字距。

## 结构

- 作用域根 `.sketch-kit`：只做皮肤开关，本身不承载表单布局（全是后代选择器）
- `.sketch-form`：纵向表单容器，与 `.sketch-kit` 必须是两个元素
- `.sketch-field`：一条字段；`.sketch-field__label` 是字段标题，位于控件上方
- 控件本体承接虚线框：单行 `.el-input__wrapper`、下拉 `.el-select__wrapper`、多行 `.el-textarea__inner`
- 多行框同款虚线，另加 `resize: vertical`
- 内层 `.el-input__inner` 不自带焦点指示，焦点框只由 kit 提供

## 尺寸与取值

| 维度 | 取值 |
| --- | --- |
| 最小高度 | `36px`（多行 `96px`） |
| 内边距 | 单行 `0 8px`；多行 `8px` |
| 圆角 | `3px` |
| 边框 | `1.5px dashed color-mix(in srgb, #1e1e24 30%, transparent)`（浅墨） |
| 底色 | `#f7f3e8` |
| 阴影 | `none` |
| 字号 | `20px`（与动作按钮同一档） |
| 默认 | 浅墨虚线框、底 `#f7f3e8`、无影、最小高 `36px` |
| hover | 框色提到 `color-mix(in srgb, #1e1e24 62%, transparent)` |
| focus / focus-within | 框色 `color-mix(in srgb, #1e1e24 62%, transparent)` + `outline: 2px solid #f7c948`、`outline-offset: 2px`、`box-shadow: none` |
| disabled | 框 `1.5px dashed color-mix(in srgb, #1e1e24 18%, transparent)`、底 `#f3efe2`、字 `#6b6b74` |
| 错误 | 错误提示文字 `#b23838` |
| placeholder | `#c9cacc` |
| label | 字号 `20px`、色 `#1e1e24`、不写字距；下限仍是 `12px` |

## 样式

```css
.sketch-kit .el-input__wrapper,
.sketch-kit .el-select__wrapper,
.sketch-kit .el-textarea__inner {
  padding: 0 8px;
  border: 1.5px dashed color-mix(in srgb, #1e1e24 30%, transparent) !important;
  border-radius: 3px !important;
  background: #f7f3e8 !important;
  box-shadow: none !important;
  min-height: 36px;
  transition: border-color 0.12s cubic-bezier(0.25, 0.1, 0.25, 1);
}

.sketch-kit .el-textarea__inner {
  padding: 8px;
  min-height: 96px;
  resize: vertical;
}

.sketch-kit .el-input__wrapper:hover,
.sketch-kit .el-select__wrapper:hover,
.sketch-kit .el-textarea__inner:hover {
  border-color: color-mix(in srgb, #1e1e24 62%, transparent) !important;
}

.sketch-kit .el-input__wrapper:focus-within,
.sketch-kit .el-select__wrapper:focus-within,
.sketch-kit .el-textarea__inner:focus {
  border-color: color-mix(in srgb, #1e1e24 62%, transparent) !important;
  outline: 2px solid #f7c948;
  outline-offset: 2px;
  box-shadow: none !important;
}

.sketch-kit .el-input.is-disabled .el-input__wrapper,
.sketch-kit .el-select.is-disabled .el-select__wrapper,
.sketch-kit .el-textarea.is-disabled .el-textarea__inner {
  border: 1.5px dashed color-mix(in srgb, #1e1e24 18%, transparent) !important;
  background: #f3efe2 !important;
  box-shadow: none !important;
}

.sketch-kit .el-input__inner::placeholder,
.sketch-kit .el-textarea__inner::placeholder {
  color: #c9cacc;
}

.sketch-kit .el-input__inner,
.sketch-kit .el-select__wrapper,
.sketch-kit .el-textarea__inner {
  letter-spacing: normal;
}

.sketch-kit .sketch-field__label {
  font-size: 20px;
  color: #1e1e24;
}
```

## 变体

- 单行输入：`.el-input__wrapper` 走浅墨虚线 + 内边距 `0 8px` + 最小高 `36px`。
- 下拉触发区：`.el-select__wrapper` 与单行输入同一套虚线框、同一 `3px` 圆角，不加任何额外描边层次。
- 多行（Long note）：同默认框 + `padding: 8px` + `min-height: 96px` + `resize: vertical`。
- 禁用态：框降到 `18%` 墨、底压成 `#f3efe2`、字 `#6b6b74`，三种载体同一取值。
- 可见性：一个界面要么整块用 kit，要么不用；禁止同一个表单里一半虚线一半实线。

## 实现注意

- **焦点语言全 kit 一套**：按钮用 `:focus-visible`、输入框用 `:focus-within`，都是同一个 `2px` outline + `2px` offset；输入框**不再**用扩散环，内层控件须显式 `outline: none`，焦点指示只由 kit 提供。
- 虚线框写的是 `!important`（用来压掉外层实线墨边），所以 hover / focus / disabled 的颜色覆盖必须在同一作用域内补回，否则会被这条 `!important` 吃掉。
- `.sketch-kit` 不能和 `.sketch-form` 挂在同一个元素上：kit 用 `.sketch-kit .sketch-form` 这类后代选择器，同级两个类不命中，表现为"表单完全没有间距"。
- 不能把 `.sketch-kit` 挂到页面根——那是全局换肤，不是用分类。
- 控件本体（`el-input` / `el-select` / `el-textarea`）的 `letter-spacing` 必须重置为 `normal`，否则会从 label 继承进输入内容。
- 虚线白名单：只允许出现在 kit 作用域内的按钮描边态、输入框 / 多行框 / 下拉框边框；卡片、表纸、弹窗与抽屉外框、列表分隔、页面装饰、图表容器一律不许，也不许把 kit 的虚线 CSS 抄进组件。
- 禁用态文字对比度豁免（WCAG 对 disabled 控件不要求 4.5:1）。
