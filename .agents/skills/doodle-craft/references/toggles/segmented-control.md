# 分段控件 `el-radio-button`

一句话：一组横向并排的印章式按钮，靠 `4px` 间距分开、每枚各带 `2px` 墨边与 `4px 8px` 双值圆角；选中段整块填柠黄 `#f7c948` 且无影。

## 结构

- 组 `.el-radio-group`：`inline-flex` 横排，`gap: 4px`
- 段 `.el-radio-button`：一枚印章
- 段的可视盒子 `.el-radio-button__inner`：承载框线、圆角、底色、内边距、字号与字重
- 选中态 `.el-radio-button__original-radio:checked + .el-radio-button__inner`：整块换底色

## 尺寸与取值

| 维度 | 取值 |
| --- | --- |
| 组布局 | `display: inline-flex` + `gap: 4px` |
| 内边距 | `8px 16px`（组件出厂 `8px 15px`，同高，仅横向 +1px） |
| 边框 | `2px solid #1e1e24`；组件把框画在 `outline` 上、`border` 恒为 `0`，须同时写 `border` 与 `outline: none` |
| 圆角 | `4px 8px`（双值，必须带 `!important`） |
| 未选中底色 | `#f7f3e8` |
| 未选中字色 | `#1e1e24` |
| 字号 / 字重 | `14px` / `700` |
| 选中 | 底 `#f7c948`、字 `#1e1e24`、框 `#1e1e24`、无影 |
| hover | 只变字色，不动底色、不加影 |
| disabled | 来源未另设取值，沿用组件出厂 |
| focus | 来源未另设取值，沿用组件出厂 |

## 样式

```css
.el-radio-group {
  display: inline-flex;
  gap: 4px;
}

.el-radio-button__inner {
  padding: 8px 16px;
  border: 2px solid #1e1e24 !important;
  border-radius: 4px 8px !important;
  outline: none;
  background: #f7f3e8 !important;
  color: #1e1e24 !important;
  font-size: 14px;
  font-weight: 700;
  box-shadow: none !important;
}

.el-radio-button__original-radio:checked + .el-radio-button__inner {
  border-color: #1e1e24 !important;
  background: #f7c948 !important;
  color: #1e1e24 !important;
  box-shadow: none !important;
}

/* hover 只变字色：底色与影必须原地不动 */
.el-radio-button__original-radio:not(:checked) + .el-radio-button__inner:hover {
  background: #f7f3e8 !important;
  box-shadow: none !important;
}
```

## 变体

- 未选中段：底 `#f7f3e8`、框 `2px solid #1e1e24`、字 `#1e1e24` `14px` / `700`、圆角 `4px 8px`。
- 选中段：底 `#f7c948`、框 `#1e1e24`、字 `#1e1e24`、**无影**；与页签同一口径。
- 尺寸：来源只给 `8px 16px` 一档内边距，没有大 / 小尺寸变体。

## 实现注意

- **`!important` 必须写**：圆角基值是双值 `4px 8px`，组件把它与额外值组合会生成 6 值非法声明，在 computed-value 阶段回落成 `0`——不写 `!important` 圆角整个消失。
- **选中态声明必须与基础声明同带 `!important`**：基础底色写了 `!important` 之后，弱一档的选中底色会被压掉，两个段会一起退成纸色。
- 组件的框画在 `outline` 上（`border` 恒为 `0`），所以"换墨边"必须同时写 `border` 与 `outline: none`，否则新旧两条线叠着。
- 相邻段靠 `outline` 贴合，组件默认会把它们连成一条——必须自己补 `gap: 4px` 才能成为两枚独立印章。
- 选中态不换阴影，与页签同口径；不要加硬偏移影把选中段做成按键。
