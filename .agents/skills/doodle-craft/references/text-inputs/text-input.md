# 输入框 `el-input`

一句话：暖纸底 + `2px` 墨色实线方框的输入件，圆角是左上小、右下大的双值 `4px 8px`，聚焦时整框转柠黄并外扩一圈淡柠黄光环；同一套几何直接复用到多行框与选择器输入区。

## 结构

- 外层 `.el-input`：承载尺寸与禁用态
- 内层 `.el-input__wrapper`：承载框线、圆角、纸底、高度、内边距与字号
- 最内 `.el-input__inner`：真正的 `<input>`，文字与 placeholder 落在这一层
- 多行走 `.el-textarea` → `.el-textarea__inner`，没有 wrapper 这一层
- 左侧字段标题 `.el-form-item__label`，宽度按字段自定
- 校验错误提示 `.el-form-item__error` 挂在控件下方

## 尺寸与取值

| 维度 | 取值 |
| --- | --- |
| 高度 | `32px` |
| 内边距 | 单行 `1px 11px`；多行 `8px 16px` |
| 圆角 | `4px 8px`（单行与多行同值） |
| 边框 | `2px solid #1e1e24` |
| 底色 | `#f7f3e8` |
| 阴影 | 默认 `none` |
| 字号 | `20px` |
| 默认 | 框 `2px solid #1e1e24`、底 `#f7f3e8`、无影 |
| hover | 框色转 `#f7c948`，其余不动 |
| focus | 框色 `#f7c948` + 外环 `0 0 0 3px color-mix(in srgb, #f7c948 20%, transparent)` |
| disabled | 来源未另设框线与底色，沿用组件出厂外观 |
| 错误 | 错误提示文字 `#b23838`（对比度 ≥ 4.5:1） |
| placeholder | `#a8abb2`（组件默认灰） |
| label 宽度 / 对齐 | 按字段自定，常用 `80px` / `100px` / `120px` 三档 |

## 样式

```css
.el-input__wrapper {
  height: 32px;
  padding: 1px 11px;
  border: 2px solid #1e1e24;
  border-radius: 4px 8px;
  background: #f7f3e8;
  box-shadow: none;
  font-size: 20px;
  transition: border-color 0.12s cubic-bezier(0.25, 0.1, 0.25, 1);
}

.el-input__wrapper:hover {
  border-color: #f7c948;
}

.el-input__wrapper.is-focus,
.el-input__wrapper:focus-within {
  border-color: #f7c948;
  box-shadow: 0 0 0 3px color-mix(in srgb, #f7c948 20%, transparent);
}

.el-input__inner::placeholder {
  color: #a8abb2;
}

.el-textarea__inner {
  padding: 8px 16px;
  border: 2px solid #1e1e24;
  border-radius: 4px 8px;
  background: #f7f3e8;
  box-shadow: none;
  font-size: 20px;
  transition: border-color 0.12s cubic-bezier(0.25, 0.1, 0.25, 1);
}

.el-textarea__inner:hover {
  border-color: #f7c948;
}

.el-textarea__inner:focus {
  border-color: #f7c948;
  box-shadow: 0 0 0 3px color-mix(in srgb, #f7c948 20%, transparent);
  outline: none;
}

.el-textarea__inner::placeholder {
  color: #a8abb2;
}

.el-form-item__error {
  color: #b23838;
}
```

## 变体

- 单行（默认）：`.el-input__wrapper` 那一套，高 `32px`、内边距 `1px 11px`。
- 多行（textarea）：与单行同源——框 `2px solid #1e1e24`、圆角 `4px 8px`、底 `#f7f3e8`，只有内边距换成 `8px 16px`、hover / focus 仍走柠黄语言。
- 手稿皮肤（虚线框）：另一种样式，见同目录 [sketched-input.md](sketched-input.md)。
- 控制条输入件（渐变填充变体）：工具条上的筛选下拉与名称搜索**必须**呈现为输入件、**不许**套按键皮肤。`2px solid #1e1e24` 边框保留、圆角 `4px 8px`，撤掉硬偏移影、字重回到 `400`；填充取 `linear-gradient(135deg, color-mix(in srgb, #6bcb77 45%, transparent), color-mix(in srgb, #6bcb77 20%, transparent))`（135° 斜向，两端都由彩笔色派生：`#6bcb77` 45% → 20%）。终点混到 `transparent` 而不是纸面色：混透即"浓度"，输入件直接坐在纸面上，将来换底色也不会留一块死色。渐变抬亮底色后 placeholder 与下拉箭头只剩约 `1.7:1`，两处一并提到 `#6b6b74`。

```css
.toolbar .el-input__wrapper,
.toolbar .el-select__wrapper {
  border: 2px solid #1e1e24;
  border-radius: 4px 8px;
  background: linear-gradient(
    135deg,
    color-mix(in srgb, #6bcb77 45%, transparent),
    color-mix(in srgb, #6bcb77 20%, transparent)
  );
  box-shadow: none;
  font-weight: 400;
}

.toolbar .el-input__wrapper:hover,
.toolbar .el-select__wrapper:hover {
  border-color: #f7c948;
}

.toolbar .el-input__wrapper.is-focus,
.toolbar .el-input__wrapper:focus-within,
.toolbar .el-select__wrapper.is-focused,
.toolbar .el-select__wrapper:focus-within {
  border-color: #f7c948;
  box-shadow: 0 0 0 3px color-mix(in srgb, #f7c948 20%, transparent);
}

.toolbar .el-input__inner::placeholder,
.toolbar .el-select__placeholder,
.toolbar .el-select__caret {
  color: #6b6b74;
}
```

## 实现注意

- 需要校验的表单必须 `:model` + `:rules` + `el-form-item prop` + `validate()`；只有 `required` 没有 `:rules` 属误导性 UI。
- 实际非必填的字段不许标必填星号。
- 弹窗内单列、宽度 ≤ 520px。
- 单行框、多行框与选择器输入区共用同一套框线几何，改一处必须三处同改。
- 渐变填充变体的 hover / focus 仍走本节的柠黄语言；作用域里的 `!important` 会压掉外层规则，必须在上面的同一作用域内补回，否则筛选下拉会丢掉悬停与聚焦反馈。
- 该渐变变体只作用于控制条上的输入件，**不得**扩散成全局输入框皮肤。
- 错误态只改提示文字色，不把边框换成红色——红色留给提示文字，`2px` 墨边不参与校验表达。
