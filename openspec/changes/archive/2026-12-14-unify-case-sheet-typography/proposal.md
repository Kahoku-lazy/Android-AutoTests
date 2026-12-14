## Why

用例项目表（`/cases/projects/:id`）的表头 18px/600、标题列 700、胶囊 16px/700、按键 16px/700 叠在一起，整张表比正文还重；编号与模块列又各自写死 14px，比表格正文档小一号。同时页头标题「家电设备-2C」的「家」字在品牌手写体里没有字形，回落到鸿蒙黑体，同一个标题里混了两套字体。这三处都是「字号字重没有单一来源」，改一次就该全平台收口。

## What Changes

- 表头字号字重从 **18px/600** 改为 **16px/400**：与正文同档，靠表头底色与行分隔区分层级；`letter-spacing` 仍为 0、仍不得 uppercase。
- 全平台字重口径统一为「只有标题加粗」：胶囊、按键、分组 tab、计数不再 700。
- 胶囊（chip）从 16px 收到 **14px/400**（标签档）；分组 tab 同步 14px/400；计数去掉等宽体，改 14px/400 正文体。
- 按键保持 **16px**（既有 `frontend-doodle-sketched-ui-kit` 要求与字段 label 同档），只把 700 改为 400。
- 用例项目表三列回到正文档：编号 **等宽 16px/400**（保留等宽，`case-project-sheet` 硬要求）、模块 **16px/400**、标题列去粗为 **16px/400**；更新时间保持 14px 元信息档。
- 分组行从 800 收到 **16px/700**；显示列浮层标题与勾选项从 16px/700 收到 14px/400，并去掉 uppercase 与字距。
- 页头标题保留品牌手写体，只把字族回退链补上手写体（`"App Brand", "App Hand", …`），缺字不再回落黑体；字号与旋转不变。
- 面包屑与「返回项目列表」键 **不改**（需求方指定，16px/800 原样保留）。
- 同步修正 `frontend-blue-white-theme` 里「表头 18px/600」与 `frontend-l4-data-surface` 的 16px 互相矛盾的口径。

## 关联文档

无 PRD 需求编号：本次来自需求方对用例项目表截图的字体反馈，方案与原型见
`temps/case-sheet-typography-proto.html`、分析见 `temps/case-sheet-typography-analysis.md`。

## Capabilities

### New Capabilities

无（不新增能力，只收口既有视觉口径）。

### Modified Capabilities

- `frontend-blue-white-theme`: 「全局字号刻度与角色映射」——表头 18px/600 改为 16px/400，补齐「只有标题加粗」的字重口径与 `font-weight` 断言场景。
- `case-project-sheet`: 新增「项目表字号只有三档」——规定项目表表头、正文、标签三档取值与编号等宽例外，并锁死面包屑与返回键不受本次收口影响。

## Impact

- 共享层：`frontend/src/shared/styles/tokens.css`（表头令牌、字族链）、`frontend/src/shared/styles/controls.css`（按键、胶囊、分段控件、搜索/下拉）、`frontend/src/shared/components/FilterTabs.vue`（分组 tab）、`frontend/src/shared/styles/visual-materials.css`（字族栈顺序如需调整）。
- 用例模块：`frontend/src/modules/case-manager/components/SheetTable.vue`、`SheetToolbar.vue`、`SheetColumnMenu.vue`、`SheetGroupCell.vue`、`ProjectSheet.style.css`。
- 波及页面（共享件）：10 处 `AppTable` 表格页、28 处 `DoodleBtn`、16 处 chip、8 处 `FilterTabs`、13 个页头标题；`/ops/users`、`/ops/model-configs` 的表头例外口径本次不新增，仍走全局 16px。
- 门禁：`npm run lint:styles`（字号下限 14px、禁字面量）、`npm run test:surfaces`（字号集合、表头字距/大写）、`npm run typecheck`。
- 无后端、无接口、无数据变更；不改路由与版式。
