## 1. 令牌与共享件（先行）

- [ ] 1.1 盘点状态条所需视觉值并登记令牌：在 `frontend/src/shared/styles/tokens.css` 增加 `--comp-stat-*`（条高、段圆角、内边距、指标字号档、图例字号档、骨架底色）；只复用既有 `--c-*` 与 `--app-space-*` / `--app-size-*`，不新增色值；若确需新色值，同步登记 `frontend/tests/token-values.json`。验证：`npm run lint:styles` 0 处，且 `git diff` 新增行无十六进制色值与裸 px。
- [ ] 1.2 新建共享状态条 `frontend/src/shared/components/StatStrip.vue`：props 为 `segments[{key,label,count,color}]`、`total`、`metrics[{label,value}]`、`loading`、`emptyText`，带 `#extra` 插槽；比例条按计数分 flex 段，零值不画段但保留图例；加载用骨架、空数据给空态；样式全部走 `var(--comp-stat-*)`。验证：`npm run typecheck` 通过，`npm run lint:styles` 0 处。
- [ ] 1.3 新增组件用例 `frontend/tests/shared/stat-strip.spec.ts`：四类分段与计数、零值仍在图例、加载不画假段、空态不渲染比例。验证：`npx vitest run tests/shared/stat-strip.spec.ts` 通过。

## 2. 任务清单

- [ ] 2.1 改 `modules/task-list/components/TaskBoard.vue`：列由 13 压到 8（编号、工作流、种类·编排、用例、执行状态、设备、创建人·时间、操作），操作列 `fixed="right"`、`tableLayout="fixed"`；工具条收成一行（工作流下拉、状态下拉、搜索、`⋯`）；「调试·清空」移入 `⋯`；分页移到表格下方同一行。验证：`npm run build` 通过 + 1600×1000 实测无横向滚动、动作列可见。
- [ ] 2.2 用 `StatStrip` 替换 `TaskStatsStrip`（五项指标：总任务取「共 N 条」、执行完成、执行中（含待执行构成）、失效（由图例中断/取消给出）、成功率），删掉重复数字；删除 `modules/task-list/components/TaskStatsStrip.vue` 与零引用的 `TaskCountBars.vue`。验证：全仓 grep 两组件 0 引用；任务页用例通过；`npm run lint:styles` 通过。
- [ ] 2.3 把「新建任务」移到 `WorkbenchHeader` 的 `#actions`，删除工具条首位的按钮与页内重复入口。验证：打开 `/tasks` 页头右侧可见「新建任务」，工具条只剩筛选。
- [ ] 2.4 改写 `frontend/tests/task-list` 下受影响的页面用例：列集合、统计呈现、分页位置、清空入口位置。验证：`npm run test` 中 task-list 相关用例全绿。

## 3. BUG 单

- [ ] 3.1 改 `modules/bug-manager/index.vue`：删四张概览卡与独立分布分区，改由 `StatStrip` 呈现（待处理/已解决/已忽略 + UI 自动化/用例编写构成）；分布图收进默认收起的「分析」区，展开后仍渲染原环形图与柱图；工具条收成一行；「同步历史错误」进页头 `⋯`；「显示行数」并入底栏分页行。验证：`/bugs` 在 1600×1000 首屏 ≥ 8 行；分布展开后环形图仍渲染。
- [ ] 3.2 删表头覆盖与图标：`modules/bug-manager/constants.ts` 的 `BUG_TABLE_COLUMNS` 去掉 `icon` 字段，`index.vue` 不再渲染 `header-*` 图标插槽；`index.style.css` 删除 `text-transform: uppercase`、`font-weight: bold !important`、`2.5px` 表头底边与 `padding 12px 16px` 覆写。验证：读取 `/bugs` 表头计算样式为 16px / 无 uppercase / 与 `/reports` 一致；`npm run lint:styles` 通过。
- [ ] 3.3 同步 `frontend/tests/bug-manager` 用例：列头文案、控制区结构、同步键位置、分页行。验证：相关用例全绿。

## 4. 用例管理

- [ ] 4.1 改 `shared/components/SketchCard.vue` 内部层级：标题取 `--app-size-lg`（20px）/ 800，正文取 `--app-size-md`（16px），meta 取 16px；`deletable` 行为不变。验证：`/cases` 七张卡名称成为视觉主位；`npm run typecheck` 通过。
- [ ] 4.2 改 `modules/case-manager/ProjectList.vue`：页头加搜索与「新建项目」，退役操作带与 `SectionDivider`；卡片删除键收进 `⋯`；空态与有卡片两态版式一致。验证：`/cases` 空态与有数据两态均无分区虚线，`npm run lint:styles` 通过。
- [ ] 4.3 改 `ProjectSheet.vue` + `components/SheetToolbar.vue`：控制区压成一行（搜索、分组、优先级、业务、列显示、新增行），「导入 YAML」「保存」上移页头，容量计数移到分页行。验证：用例表控制区只有一行；保存按钮带未保存计数且 0 时置灰；`npm run test` 中 case-manager 用例全绿。

## 5. 测试报告

- [ ] 5.1 改 `modules/report-generator/index.vue`：三张统计卡改 `StatStrip`（SOP / 智能体 / 新文档 / 旧版），工具条合并为一行（来源 chip、搜索、日期区间、排序），分页移到底栏。验证：`/reports` 在 1600×1000 首屏 ≥ 8 行；来源筛选仍复用同一张表。
- [ ] 5.2 同步 `frontend/tests/report-generator` 用例：统计呈现、工具条结构、分页位置。验证：相关用例全绿。

## 6. 收口

- [ ] 6.1 四页横向走查：页头 / 状态条 / 工具条 / 数据区 / 分页五段一致；模块色只做 accent；无残留旧统计卡样式。验证：四页截图与 `temps/ai-tasks-redesign.png` 对照。
- [ ] 6.2 全量门禁：`cd frontend && npm run lint:styles && npm run typecheck && npm run test && npm run build`，四项全绿。
- [ ] 6.3 令牌收口复核：`git diff` 中 `modules/**` 与 `shared/components/**` 的新增行不出现颜色/字号/间距/圆角/阴影字面量；新增色值已在 `token-values.json` 登记。验证：人工逐行复核 + `npm run lint:styles`。
