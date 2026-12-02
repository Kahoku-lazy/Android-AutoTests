# 级联选择 `el-cascader`

一句话：输入区外观与选择器完全一致——纸底 `#f7f3e8`、`2px` 墨边、`4px 8px` 双值圆角；展开后是多级并排的下拉面板，逐级点选。

## 结构

- 外层 `.el-cascader`：承载尺寸与禁用态
- 输入区：与选择器同款框线几何，落在内层 `.el-input__wrapper`
- `.el-cascader__search-input` / 占位文字：输入区里的文字层
- `.el-cascader__dropdown`：展开面板容器，底色 `#f7f3e8`
- `.el-cascader-panel`：面板内部按层级排成多列菜单，逐列展开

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
| 展开面板 | 与选择器下拉弹层同口径：底色 `#f7f3e8`，其余按组件默认 |
| placeholder | `#a8abb2`（组件默认灰） |

## 样式

```css
.el-cascader .el-input__wrapper {
  height: 32px;
  padding: 1px 11px;
  border: 2px solid #1e1e24;
  border-radius: 4px 8px;
  background: #f7f3e8;
  box-shadow: none;
  font-size: 20px;
  transition: border-color 0.12s cubic-bezier(0.25, 0.1, 0.25, 1);
}

.el-cascader .el-input__wrapper:hover {
  border-color: #f7c948;
}

.el-cascader .el-input__wrapper.is-focus,
.el-cascader .el-input__wrapper:focus-within {
  border-color: #f7c948;
  box-shadow: 0 0 0 3px color-mix(in srgb, #f7c948 20%, transparent);
}

.el-cascader .el-input__inner::placeholder,
.el-cascader__placeholder {
  color: #a8abb2;
}

.el-cascader__dropdown,
.el-cascader-panel {
  background: #f7f3e8;
}
```

## 变体

- 单选（默认）：输入区外观与 [select.md](select.md) 一致，展开面板按级分列，选到哪一级就在哪一级收起。
- 单值取值变体：`emitPath: false` 时绑定值是末级节点本身，控件外观不变，只改值的形状。
- 多选：来源未给多选（勾选、折叠标签）的独立取值，多选沿用同一输入区与同一面板底色。

## 实现注意

- `emitPath` 默认 `true`：绑定值是整条路径数组。需要单值时必须显式 `emitPath: false`，否则拿到的永远是数组。
- 输入区与选择器同源，改框线 / 圆角 / 柠黄聚焦语言要两处同改。
- 面板被传送到页面根部，只写 `.el-cascader__dropdown` 而不带层级容器，不会命中内部列滚动区；底色写在面板容器上即可，列内不再叠底色。
- 校验走表单层：`:model` + `:rules` + `el-form-item prop` + `validate()`；错误提示文字 `#b23838`。
