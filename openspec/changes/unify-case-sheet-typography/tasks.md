## 1. 共享令牌与控件（P0）

- [x] 1.1 表头收到 16/400：`frontend/src/shared/styles/tokens.css` 的 `--comp-table-flat-header-size` 改 `--app-size-md`、`--comp-table-flat-header-weight` 改 `--app-font-weight-regular`。验证：`/cases/projects/:id`、`/bugs`、`/devices`、`/reports`、`/tasks`、`/serial-log`、`/ops/users` 的 `th` 计算值均为 16px/400，`letter-spacing` 0。
- [x] 1.2 胶囊走标签档：`frontend/src/shared/styles/controls.css` 的 `.control-chip` 字号改 `--app-size-14`、字重改 `--app-font-weight-regular`。验证：用例表行内四类胶囊计算值 14px/400，描边与底色不变。
- [x] 1.3 按键只去加粗：同文件 `.control-key` 的 `font-weight` 改 `--app-font-weight-regular`，字号保持 `--app-size-xs`（16）。验证：`DoodleBtn` 计算值 16px/400，`min-height` 与 hover 位移不变。
- [x] 1.4 分组页签 14/400：`frontend/src/shared/components/FilterTabs.vue` 的 `.filter-tab` 字号改 `--app-size-14`、字重改 400；`.filter-tab-count` 同步 14/400 并去掉卡片数字体。验证：用例表「分组」三个页签计算值 14px/400，`:focus-visible` 与 active 态仍可辨。
- [x] 1.5 计数改正文体：`frontend/src/modules/case-manager/components/SheetToolbar.vue` 的 `.sheet-count` 去 `--app-font-mono`、字重改 400，字号保持 14。验证：计算字体族落在 `App Sans`。

## 2. 用例项目表私有类（P0）

- [x] 2.1 三列回到正文档：`components/SheetTable.vue` 的 `.case-id` 字号改 16（保留 `--app-font-mono`、字重 400）、`.case-text` 字号改 16、`.case-title` 字重改 400。验证：三列计算值 16px，编号字族为等宽。
- [x] 2.2 分组行与组计数：`components/SheetGroupCell.vue` 的 `.case-group` 字重改 `--app-font-weight-bold`，`.case-group__count` 去等宽体、字号 16、字重 400。验证：分组态下组名 16/700、条数 16/400。
- [x] 2.3 显示列浮层：`components/SheetColumnMenu.vue` 的 `.sheet-col__title` 改 14/400 并删除 `text-transform: uppercase` 与 `letter-spacing`，`.sheet-col__item` 改 14/400。验证：浮层标题无大写、无字距；勾选项 14px。
- [x] 2.4 表下备注：`ProjectSheet.style.css` 的 `.case-sheet-note` 改 `--app-size-14`。验证：备注计算值 14px/400。

## 3. 页头标题字族链（P2）

- [x] 3.1 `frontend/src/shared/styles/visual-materials.css` 的 `--font-family-brand` 改为 `"App Brand", "App Hand", "App Sans", …`（顺序：品牌体 → 手写体 → 正文体）。验证：`/cases/projects/17` 标题「家电功能测试用例」的「家」不再渲染为黑体（截图 `temps/after-title-zoom.png`）；13 个页头布局不变。
- [x] 3.2 复核字体登记门禁：`npm run lint:fonts` 通过（4 个已登记字体）。验证：0 命中。

## 4. 门禁与实测（全部批次）

- [x] 4.1 `cd frontend && npm run lint:styles`：全部批次通过，新增行无字号/字重/间距字面量。
- [x] 4.2 `cd frontend && npm run typecheck`：无类型错误。
- [x] 4.3 `cd frontend && npm run build`：构建通过（26.45s）。
- [x] 4.4 浏览器实测（`http://127.0.0.1:5173`，脚本 `temps/verify_typography.mjs`）：25 条断言全 PASS —— 表头 16/400、胶囊 14/400、按键 16/400、页签 14/400、编号等宽 16/400、模块与标题 16/400、面包屑与返回键 16/800、页头标题 24px 且字族含 `App Hand`、显示列浮层 14/400 无大写。
- [x] 4.5 逐页目检：`/cases/projects/:id`、`/bugs`、`/devices`、`/reports`、`/tasks`、`/serial-log`、`/ops/users` 均已截图核对，无折行、无截断、无挤压；`/knowledge` 无表格，不涉及。
- [x] 4.6 既有门禁回归：`npm test` 718 条全通过；`npm run test:surfaces` 的 5 条 `/reports` 失败为**存量**（报告页签清单过期：`surfaces.manifest.json` 仍引用已下线的「阶段 / 事件流 / 原始记录」页签），已用 `git stash` 在改动前跑同一命令复现，与本次字体改动无关。

## 5. 收口

- [x] 5.1 `openspec validate unify-case-sheet-typography --strict` 通过。
- [ ] 5.2 归档：`openspec archive unify-case-sheet-typography`，把 delta 合入主规格（等需求方看过实际页面后再归档）。
- [x] 5.3 与代码同批维护文档：`.agents/rules/frontend/layout.md` 第 3 条已覆盖本次口径，无需改。
