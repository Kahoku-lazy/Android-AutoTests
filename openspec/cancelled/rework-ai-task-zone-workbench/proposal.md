## Why

侧栏「AI任务」组四页（任务清单 / 用例管理 / BUG 单 / 测试报告）现在有三套壳子、四种统计形态、五种表头写法：任务页 13 列把最右的动作列推出屏幕（容器 1246px，内容 1720px），BUG 页把 604px 首屏给概览与分布、列表首屏只剩 1 行，报告页首屏 4 行，项目卡把名称放在小号手写位、描述占主位。四页要完成的事是连续的（跑任务 → 维护用例 → 处置缺陷 → 读报告），界面却各写各的。

## What Changes

- **四页统一工作台骨架**：页头（标题 + 副标题 + 右侧主操作）→ 一条状态条 → 一条工具条 → 一个数据区 → 底栏分页；页面 MUST NOT 再出现第二条工具带或表格上方的分页行。
- **新增共享件 `StatStrip`（状态条）**：100% 比例条 + 图例计数 + 右侧指标，替代四页各自的大块统计卡；配平台令牌 `--comp-stat-*`。
- **令牌先行（硬约束）**：本单所有新增视觉值 MUST 先登记到 `shared/styles/tokens.css` 或 `shared/styles/tokens/*.css`，模块与组件样式只写 `var()`；新增色值 MUST 先登记 `frontend/tests/token-values.json`；`npm run lint:styles` MUST 为 0 处。
- **任务清单**：列 13 → 8（编号、工作流、种类·编排、用例、状态、设备、创建人·时间、操作），附件/耗时/费用移出列表；操作列吸附右侧；五项统计改由状态条呈现；「新建任务」上移页头；「调试·清空」收进 `⋯`；分页移到底栏。
- **BUG 单**：四张概览卡并入状态条，分布图默认折叠为「分析」区（图表内容不变）；「同步历史错误」从分页行收进 `⋯`；「显示行数」并入底栏；表头去掉 emoji 图标，只留文字；删除模块对表头字重与 `uppercase` 的覆写。
- **用例管理**：项目卡名称回到主位（标题 20 / 正文 16），删除常驻的 ×，删除控件收进 `⋯`；「新建项目」与搜索上移页头，退役「操作带 + 分区虚线」；用例表工具条两行压成一行，导入与保存上移页头。
- **测试报告**：三张统计卡改为状态条（SOP / 智能体 / 新文档 / 旧版），工具条合并为一行，分页移到底栏；列集合以 `report-ai-task-list` 为准（已删「结果摘要」列），打开方式不变。
- **BREAKING**（视觉契约）：BUG 表头由「图标 + 文字」改为「纯文字」；「同步历史错误」不再位于分页行；任务清单不再渲染环形占比图与按智能体柱图（迁移见下）。
- **不做**：不改字号刻度（实测 8 列在 20px 正文下只需 1200px < 1246px，见 design.md D2）；不改接口、路由、权限与业务口径；不新增浮层层级（抽屉版式由 `overlay-taxonomy` 另行收口）。

## 关联文档

无 PRD 编号。需求入口为 2026-12-03 会话结论；可审阅产物为方案与可点原型 `temps/ai-tasks-redesign-proto.html`、对照板 `temps/ai-tasks-redesign.png`。

## Capabilities

### New Capabilities

- `ai-task-zone-workbench`: 「AI任务」组四页共用的工作台骨架与控件口径——页头主操作、单条状态条、单工具条、底栏分页、动作列吸附、列预算与首屏行数、状态条共享件契约、令牌先行。

### Modified Capabilities

- `task-list-module`: 「任务清单展示任务结果占比」「任务清单展示五项任务统计」「任务清单工具栏布局与工作流下拉筛选」「Task list page opts into the platform card font via a page-level switch」四条改写为状态条呈现、8 列预算与页头主操作；「任务清单按智能体展示任务柱状图」退役（迁移：P2 分析抽屉重建）。
- `bug-ticket-management`: 「BUG 列表的列头图标与首列身份单元」改为纯文字列头；「BUG 列表控制区排布与控件皮肤」改为单工具条 + 底栏分页，同步键进 `⋯`。
- `case-project-sheet`: 「项目列表的分区虚线」退役；「项目表控制区只用共享件」改为单行控制区 + 页头导入/保存。

## Impact

- 前端页面：`modules/task-list/{index.vue,components/TaskBoard.vue,components/TaskStatsStrip.vue}`、`modules/bug-manager/{index.vue,index.style.css,constants.ts}`、`modules/case-manager/{ProjectList.vue,ProjectSheet.vue,components/SheetToolbar.vue}`、`modules/report-generator/{index.vue,index.style.css,constants.ts}`。
- 共享件：新增 `shared/components/StatStrip.vue`；修正 `shared/components/SketchCard.vue` 的标题/正文层级（标题取大档、正文取小档）；复用 `WorkbenchHeader`（`#actions`）、`AppTable`、`FilterTabs`、`DoodleBtn`、`usePagination`、三态组件，不修改它们的默认外观。
- 令牌：新增 `--comp-stat-*` 平台令牌（`tokens.css`）；四个模块令牌文件只补该页实际用到的新键；预计不新增色值，若新增须同步 `frontend/tests/token-values.json`。
- 门禁与测试：`npm run lint:styles`、`npm run typecheck`、`npm run test`；`frontend/tests/{task-list,bug-manager,case-manager,report-generator}` 下的页面级用例需同步改写，新增 `StatStrip` 组件用例。
- 不涉及后端接口、路由、权限与数据结构；「任务详情 `/tasks/:id`」属 P1 独立变更，不在本单。
