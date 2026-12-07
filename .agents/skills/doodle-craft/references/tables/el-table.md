# 表格 `el-table` `.ac-table`

数据列表页主体区那张表：暖白表头压一道 2px 墨线，表体是一整块纸，行与行之间不画网格线。识别点就是「只有表头有分隔线」。

## 结构

- 表纸外壳（可选，`AppTable` 传 `accent` 时套上，见 [table-sheet.md](table-sheet.md)）→ 列头 `th.el-table__cell` → 数据行 `td.el-table__cell`
- 列头文字被组件包在 `.cell` 里，单行不折要加在 `th .cell` 上，不加在 `th` 上
- 数据行四种底色：普通 / 斑马纹 / hover / 选中；选中行类名唯一 `is-selected`（兼容组件的 `current-row`）
- 表体**只做横向滚动**，不设竖直滚动

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 表头底 | `#f3efe2` |
| 表头字 | `#1e1e24`、字重 `700`、`uppercase`、`letter-spacing: 0.04em` |
| 表头下框 | `2px solid #1e1e24` |
| 单元格底 | `#f7f3e8` |
| 单元格下框 | `1px solid transparent`（只为保住行高，**不画网格线**） |
| hover 行底 | `#f3efe2` |
| 斑马纹底 | `color-mix(in srgb, #d8d2c4 25%, #f7f3e8)` |
| 选中行底 | `color-mix(in srgb, #a78bfa 18%, #f7f3e8)` |
| 圆角 | `4px 10px` + `overflow: hidden` |
| 外框 | 不覆盖，走组件默认 |
| 列头字号 | `16px`（单行不折，`white-space: nowrap` 加在 `th .cell` 上） |
| 单元格值字号 | `20px`（名称 / 编号 / 标题一类主文本，正文档） |
| 状态标签 / 胶囊 / 操作键字号 | `16px`（小标签与按钮档，与正文档区分） |
| 时间 / 日期字号 | `16px`（单行或格内第二行都取小标签档） |

**判定口诀**：值文本 `20px`；列头、状态胶囊、操作键、时间戳一律 `16px`。列宽按这两档复核，不要靠改字号避免折行。

## 样式

```css
.ac-table {
  border-radius: 4px 10px;
  overflow: hidden;
}

/* 列头：16px 单行 */
.el-table th.el-table__cell {
  background: #f3efe2;
  color: #1e1e24;
  font-size: 16px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  border-bottom: 2px solid #1e1e24;
}
.el-table th.el-table__cell .cell {
  white-space: nowrap;
}

/* 单元格：1px 透明下框保住行高，不画网格线 */
.el-table td.el-table__cell {
  background: #f7f3e8;
  border-bottom: 1px solid transparent;
}

/* hover 行 */
.el-table .el-table__body tr:hover > td.el-table__cell {
  background: #f3efe2;
}

/* 斑马纹：只在本主题壳内，排除选中行 */
.wb-shell .ac-table .el-table__body tr.el-table__row--striped:not(.is-selected) > td.el-table__cell {
  background: color-mix(in srgb, #d8d2c4 25%, #f7f3e8);
}

/* 选中行 */
.wb-shell .ac-table .el-table__body tr.is-selected > td.el-table__cell {
  background: color-mix(in srgb, #a78bfa 18%, #f7f3e8);
}
```

## 变体 / 状态

- **普通行**：底 `#f7f3e8`，与整块表体同色- **斑马纹行（`el-table__row--striped`）**：底 `color-mix(in srgb, #d8d2c4 25%, #f7f3e8)`；**只在 `.wb-shell` 主题壳内生效**，并排除选中行（`:not(.is-selected)`）
- **hover 行**：底 `#f3efe2`，与表头同色；优先级低于选中行，悬停在选中行上仍是选中色
- **选中行**：`is-selected`（兼容 `current-row`），底 `color-mix(in srgb, #a78bfa 18%, #f7f3e8)`
- **空表**：`emptyText` / `#empty` 插槽接管整块表体，皮肤不参与
- **加载中**：`loading` 接管，表体铺遮罩，不换成骨架
- **带表纸**：`AppTable` 传 `accent` 时外壳换成 `.sketch-sheet`，见 [table-sheet.md](table-sheet.md)

## 变体：flat 平面白底（试点）

`AppTable` 传 `skin="flat"` 时切到这套皮肤，来源是 `ops-console/table.style.css`；当前只有 `bug-manager` 试点，其余页面不传即维持基础皮肤。

| 维度 | 基础皮肤 | flat |
| --- | --- | --- |
| 表纸底 / 影 | `#f7f3e8` + 4px 硬影 | 纯白 + 无影 |
| 表头下框 | `2px` 墨 | `1px` 墨 14% |
| 表头字重 / 对齐 | `700` / 跟随列 | `400` / 统一居中 |
| 表头字号 | `16px` | `20px` |
| 单元格字号 | `20px` | `16px` |
| 单元格 padding | 由页面给 | `13px 12px` |
| hover 底 | 表头色 `#f3efe2` | accent 混 `12%` 白 |

注意：flat 的字号档与基础皮肤**相反**（表头 20 / 值 16）。全站推广前必须先裁决以哪套为准，见 `openspec/changes/pilot-flat-table-skin/tasks.md` 4.3。

## 使用约束

- 全站共用 `AppTable`（见 [table-sheet.md](table-sheet.md)），**不要**另包一层自己的表皮肤
- 扁列表不再套 `el-card`；需要分组容器时用 `.doc-section` 或 `AppCard`
- 固定表头的高度通过 `height` 属性透传，不写死表体高度
- 加载走 `loading`、空态走 `emptyText` / `#empty`，两者不同时出现
- 斑马纹与选中行底色画在 `> td.el-table__cell` 上；全局单元格底色同样落在这层且同为 `!important`，两条状态规则必须同权重声明才盖得住
- 表体不设竖直滚动：长列表靠分页收口，见 [pagination.md](pagination.md)
- 列挤了就裁列或调列宽，**不要**为了塞下内容把 `20px` 值文本降到 `16px`
