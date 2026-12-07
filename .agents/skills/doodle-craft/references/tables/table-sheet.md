# 表纸 `AppTable` `.sketch-sheet`

表格外面那张「贴在纸面上的纸」：一道细描边 + 纸底 + 四角不对称圆角 + 右下角一块 4px 实心硬影。识别点是影子是**硬块**而不是雾。

## 结构

- `.sketch-sheet` 外壳 → 内部 `el-table`（列头 / 数据行 / 空态区）；外壳只负责皮肤，不参与表内排版
- 外壳裁掉溢出的内容（`overflow: hidden`），让内部表格的 `4px 10px` 圆角贴着外壳内缘走
- 外壳**不旋转**（`transform: none`）：倾斜只属于卡片网格，表体永远摆正
- `AppTable` props：`columns` / `dataSource` / `rowKey`（默认 `id`）/ `striped` / `border` / `loading` / `emptyText`（默认「暂无数据」）/ `tableLayout` / `rowClassName` / `accent`
- 插槽与能力：`columns[].children` 分组表头 · `#header-<prop>` 自定义表头 · `#cell-<prop>` 单元格 · `#empty` 空态 · `ref.tableRef` 取底层表格实例
- 透传：`$attrs` 落到 `el-table` 上，`height` 一类组件原生属性直接写给 `AppTable`

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 描边 | `1px solid #c9cacc` |
| 底色 | `#f7f3e8` |
| 圆角 | `2px 6px 2px 4px`（四角不对称，不是正圆角） |
| 硬影 | `4px 4px 0 0` + 调用方 `accent`；缺省墨色 `#1e1e24` |
| 溢出 | `overflow: hidden` |
| 旋转 | `transform: none`（表体不旋转） |
| 无影变体阴影 | `box-shadow: none`，描边、圆角、底色都不变 |
| 内层表格圆角 | `4px 10px`（见 [el-table.md](el-table.md)） |

## 样式

```css
.sketch-sheet {
  border: 1px solid #c9cacc;
  background: #f7f3e8;
  border-radius: 2px 6px 2px 4px;
  box-shadow: 4px 4px 0 0 var(--sketch-accent, #1e1e24);
  overflow: hidden;
  transform: none;
}

/* 无影变体：只在该变体的作用域内生效，共享的硬影声明不动 */
:deep(.sketch-sheet) {
  border: 1px solid #c9cacc;
  border-radius: 2px 6px 2px 4px;
  box-shadow: none;
}
```

## 变体 / 状态

- **有影（默认）**：硬影取 `accent`，缺省墨色 `#1e1e24`；斑马纹与表纸皮肤只在本主题壳内出现
- **无影变体**：`box-shadow: none`，描边、圆角、底色一概不变，只让它「陷进纸面」而不是浮起来
- **flat 变体（`skin="flat"`）**：无影 + 纯白底 + 细线表头，见 [el-table.md](el-table.md) 的 flat 小节
- **去影不波及表内按钮**：`el-button` 的 `2px` 位移硬影保留
- **斑马纹 / hover / 选中行**：由表格皮肤负责，见 [el-table.md](el-table.md)
- **空态 / 加载**：外壳不参与，走 `emptyText` / `#empty` 与 `loading`

## 使用约束

- 全套只有这一套通用表外壳；**不要**再包一层自己的表皮肤
- `accent` 是调用方参数，硬影色由它注入，组件本身不写死颜色
- 需要固定表头时用 `height` 透传给 `el-table`，不在外壳上另设高度
- 外壳不承担状态：加载走 `loading`、空态走 `emptyText` / `#empty`，不在外壳上叠提示条
- 扁列表不套 `el-card`；需要分组容器时用 `.doc-section` 或 `AppCard`，外壳只包表格
- 无影变体是**作用域变体**，不是全局开关：只在需要的区块上套，不改共享的 `.sketch-sheet` 声明
