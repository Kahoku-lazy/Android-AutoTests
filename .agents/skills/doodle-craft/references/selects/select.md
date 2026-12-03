# 选择器 `el-select`

一句话：外观与单行输入框同一套——纸底 `#f7f3e8`、`2px` 墨边、`4px 8px` 双值圆角，聚焦时整框转柠黄并外扩淡柠黄光环；下拉弹层也落在 `#f7f3e8` 纸底上。

## 结构

- 外层 `.el-select`：承载尺寸与禁用态
- 内层 `.el-select__wrapper`：与 `el-input__wrapper` 同款输入区（框线 / 圆角 / 纸底 / 高度 / 内边距 / 字号全同）
- `.el-select__placeholder` / `.el-select__selected-item`：占位文字与选中值
- `.el-select__caret`：右侧下拉箭头
- `.el-select__popper`：下拉弹层容器，底色 `#f7f3e8`

## 尺寸与取值

| 维度 | 取值 |
| --- | --- |
| 高度 | `32px` |
| 内边距 | `1px 11px` |
| 圆角 | `4px 8px` |
| 边框 | `2px solid #1e1e24` |
| 底色 | `#f7f3e8` |
| 阴影 | 默认 `none` |
| 字号 | `20px` |
| 默认 | 框 `2px solid #1e1e24`、底 `#f7f3e8`、无影 |
| hover | 框色转 `#f7c948`，其余不动 |
| focus | 框色 `#f7c948` + 外环 `0 0 0 3px color-mix(in srgb, #f7c948 20%, transparent)` |
| disabled | 来源未另设框线与底色，沿用组件出厂外观 |
| 下拉弹层 | 底色 `#f7f3e8`，其余按组件默认 |
| placeholder | `#a8abb2`（组件默认灰） |

## 样式

```css
.el-select__wrapper {
  height: 32px;
  padding: 1px 11px;
  border: 2px solid #1e1e24;
  border-radius: 4px 8px;
  background: #f7f3e8;
  box-shadow: none;
  font-size: 20px;
  transition: border-color 0.12s cubic-bezier(0.25, 0.1, 0.25, 1);
}

.el-select__wrapper:hover {
  border-color: #f7c948;
}

.el-select__wrapper.is-focused,
.el-select__wrapper:focus-within {
  border-color: #f7c948;
  box-shadow: 0 0 0 3px color-mix(in srgb, #f7c948 20%, transparent);
}

.el-select__placeholder {
  color: #a8abb2;
}

.el-select__popper,
.el-select-dropdown {
  background: #f7f3e8;
}
```

## 变体

- 单选（默认）：输入区同上，弹层底色 `#f7f3e8`。
- 多选：来源只规定"输入区同单行框、弹层底色 `#f7f3e8`"，未单独描述标签堆叠与折叠的取值；多选沿用同一输入区与同一弹层底色，不另设取值。
- 控制条筛选下拉（渐变填充变体）：工具条上的筛选下拉与名称搜索**必须**呈现为输入件、**不许**套按键皮肤——`2px solid #1e1e24` 边框保留、圆角 `4px 8px`，撤掉硬偏移影、字重回到 `400`；填充取 `linear-gradient(135deg, color-mix(in srgb, #6bcb77 45%, transparent), color-mix(in srgb, #6bcb77 20%, transparent))`。渐变抬亮底色后 placeholder 与下拉箭头只剩约 `1.7:1`，两处一并提到 `#6b6b74`。

```css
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

.toolbar .el-select__wrapper:hover {
  border-color: #f7c948;
}

.toolbar .el-select__wrapper.is-focused,
.toolbar .el-select__wrapper:focus-within {
  border-color: #f7c948;
  box-shadow: 0 0 0 3px color-mix(in srgb, #f7c948 20%, transparent);
}

.toolbar .el-select__placeholder,
.toolbar .el-select__caret {
  color: #6b6b74;
}
```

## 实现注意

- 选择器输入区与单行输入框共用同一套框线几何，改一处必须两处同改。
- 渐变填充变体只作用于控制条上的输入件，**不得**扩散成全局皮肤；作用域里的 `!important` 会压掉外层规则，hover / focus 必须在同一作用域内补回。
- 校验走表单层：`:model` + `:rules` + `el-form-item prop` + `validate()`；错误提示文字 `#b23838`。
- 弹层被传送到页面根部，皮肤作用域内的选择器要能命中弹层容器；只写 `.el-select__wrapper` 不会给弹层上底色。
- 占位文字用组件默认灰 `#a8abb2`，不要为了"更清楚"把它压到墨色——选中值与占位文字必须还能分辨。
