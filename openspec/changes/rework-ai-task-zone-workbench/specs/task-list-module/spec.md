## MODIFIED Requirements

### Requirement: 任务清单展示五项任务统计

任务清单页 SHALL 在数据表之上以**一条状态条**展示五个统计指标：**总任务数**、**执行完成数**、**成功率**、**执行中任务数**、**失效任务数**。统计 MUST 来自服务端的只读统计接口，MUST NOT 由前端对已加载的任务行自行汇总（列表接口只返回最近 100 条，自行汇总会给出错误总数）。统计接口 MUST 只统计当前用户可见的任务，且 MUST 用一次聚合查询得出，MUST NOT 读取任务明细行。

各指标口径：

- **总任务数** MUST 覆盖全部状态的任务，以状态条右侧「共 N 条」呈现。
- **执行完成数** MUST 为成功任务数 + 失败任务数；成功任务 MUST 包含状态 `completed` 与 `success`。
- **成功率** MUST 定义为「成功任务数 ÷ 执行完成数」，分母 MUST NOT 包含取消与中断；执行完成数为 0 时 MUST 显示「—」，MUST NOT 显示 0%。
- **执行中任务数** MUST 为状态 `running` 与 `pending` 之和；状态条 MUST 同时给出「执行中 X / 待执行 Y」的构成。
- **失效任务数** MUST 为状态 `interrupted` 与 `cancelled` 之和；其构成由图例中的「中断 / 取消」两项给出，MUST NOT 再单独占一个指标位。

状态条比例条的四类 MUST 分别对应：成功 `completed`/`success`、失败 `failed`、中断 `interrupted`、取消 `cancelled`；待执行、执行中与暂停 MUST NOT 进入比例条。同一个计数 MUST NOT 在状态条内出现两次。统计信息 MUST 与任务列表同源刷新：列表因删除、清空、重跑或运行态轮询而更新时，统计 MUST 一并更新；MUST NOT 为统计单独新增定时器。

#### Scenario: 统计条给出五项指标

- **WHEN** 用户打开任务清单页，库中有 15 条任务且其中 1 条执行中、2 条待执行
- **THEN** 状态条给出总任务 15、执行完成数、成功率、执行中 3 与失效任务数
- **AND** 五项都不依赖前端对列表行求和

#### Scenario: 成功率只统计成功与失败

- **WHEN** 库中有 9 条成功、1 条失败、2 条执行中、3 条取消、2 条中断
- **THEN** 成功率为 90%（9 ÷ 10）
- **AND** 分母不是 16，取消与中断不参与成功率
- **AND** 执行完成为 10、失效任务为 5、执行中为 2、总任务为 17

#### Scenario: 取消与中断只计入失效任务

- **WHEN** 库中只有 3 条取消与 2 条中断，没有任何成功或失败
- **THEN** 失效任务显示 5，构成由图例「中断 2 / 取消 3」给出
- **AND** 成功率显示「—」，MUST NOT 显示 0%

#### Scenario: 执行中合并待执行

- **WHEN** 库中有 1 条 `running` 与 4 条 `pending`
- **THEN** 执行中指标显示 5
- **AND** 构成为「执行中 1 / 待执行 4」

#### Scenario: 没有已结束任务时显示「—」

- **WHEN** 库中只有 2 条待执行任务
- **THEN** 成功率显示为「—」
- **AND** MUST NOT 显示 0%

#### Scenario: 只统计当前用户可见的任务

- **WHEN** 库中存在属于其他用户智能体范围的任务
- **THEN** 五项指标都不包含这些任务

#### Scenario: 删除任务后统计同步更新

- **WHEN** 用户在清单页删除一条任务
- **THEN** 总任务数减 1，成功率随之重算
- **AND** MUST NOT 需要手动刷新页面

### Requirement: 任务清单工具栏布局与工作流下拉筛选

任务清单的工具条 MUST 只有一行：工作流筛选下拉、执行状态筛选下拉、关键字搜索与「⋯」运维菜单。工作流筛选 MUST 是下拉控件，选项 MUST 为「全部」加当前存在的每个工作流；选项数据 MUST 复用 `/api/tasks/` 响应里的 `workflows`（该字段由后端 `ai_assistant.api.list_sop_workflows()` 提供，已删除的工作流不出现），前端 SHALL NOT 另拉一份或在前端重算工作流清单。

「新建任务」MUST 位于页头右侧，MUST NOT 占工具条的筛选位。「调试 · 清空」MUST 收进「⋯」菜单，MUST NOT 出现在工具条主路径上。工具条 MUST NOT 渲染「显示行数」标签或行数按钮组。

工具条与上方状态条、与下方表格之间的垂直间距 MUST 不小于 16px。分页 MUST 位于数据表下方，同一行内左给「第 X / Y 页 · 共 N 条」、右给「上一页 / 下一页」；不可点击时 MUST 呈灰底灰边并撤除位移阴影，与可点态可区分。

#### Scenario: 工作流用下拉筛选

- **WHEN** 打开 `/tasks`
- **THEN** 工作流筛选是一个下拉，默认显示「全部」，展开后列出当前每个工作流名
- **AND** 选择一个工作流后表格只剩该工作流的任务

#### Scenario: 工具条上下留白

- **WHEN** 检查工具条
- **THEN** 它与上方状态条的间距、与下方表格的间距都不小于 16px
- **AND** 工具条内只有一行控件

#### Scenario: 翻页键靠右且禁用置灰

- **WHEN** 任务只有 1 页
- **THEN** 「上一页 / 下一页」位于表格下方同一行的右端，且两键均为灰底灰边、无位移阴影
- **AND** 多页时可用键恢复原底色与阴影

#### Scenario: 运维动作不在主路径

- **WHEN** 检查工具条
- **THEN** 工具条内只有筛选控件与「⋯」菜单
- **AND** 「调试 · 清空」只在「⋯」菜单展开后可见

#### Scenario: 分页在表格下方

- **WHEN** 任务多于 10 条
- **THEN** 「第 X / Y 页 · 共 N 条」与「上一页 / 下一页」出现在表格下方同一行
- **AND** 表格上方不再出现分页控件

### Requirement: Task list page opts into the platform card font via a page-level switch

全局默认字体为鸿蒙黑体（首族 `HarmonyOS Sans SC`，见 `frontend-l0-design-tokens`），`/tasks` 页面根节点 MUST 继续带 `task-font-pilot` 作用域类以保留历史标记，但该作用域 MUST 只做两件事：把 `--app-font` 指向 `var(--app-font-card)`、把 `--el-font-family` 指向 `var(--app-font)`。二者与全局默认同值，该作用域 MUST 是 no-op，MUST NOT 再声明 `font-synthesis: none`。

卡片字体族与其字体文件 MUST 由平台共享层提供（`shared/styles/card-fonts.css` + `--font-card*` 令牌：`TaskPilotLatin` / `TaskPilotNaipao` / `TaskPilotChinese`）。其中卡片标题 MUST 取装饰位 `--font-hand`（手写体：中文 `TaskPilotChinese` / 拉丁 `TaskPilotNaipao`），卡片正文 MUST 首选 `HarmonyOS Sans SC`，卡片大数字 MUST 以 `TaskPilotLatin`（Cabin Sketch）打头后回落到鸿蒙。试点样式 MUST NOT 自带 `@font-face`，MUST NOT 另建第二套字体栈。

字号 MUST 跟随全局三档刻度（正文 20px / 标题 24px / 状态与小标签 16px），试点 MUST NOT 为页面单独放大或缩小任何文本。

字重 MUST 走全局 `font-synthesis: weight`：鸿蒙的 400 / 600 / 700 由真字重渲染，800 等无真字形的字重允许由浏览器合成加粗，MUST NOT 在该页局部关闭。状态条的文字分三档：图例与构成为 `--app-size-md`（16px）、字重 700；指标标签为 `--app-size-lg`（20px）、字重 700；指标主数值 MUST 保持 `--app-size-2xl`（32px），字族取卡数字位。

#### Scenario: Only the task list page changes font

- **WHEN** 依次打开 `/tasks` 与 `/dashboard`，分别读取页面标题与正文的计算 `font-family`
- **THEN** 两页字体栈均以 `HarmonyOS Sans SC` 开头
- **AND** 两页回退链均含 `PingFang SC` 与系统黑体栈

#### Scenario: Type scale is untouched by the pilot

- **WHEN** 在 `/tasks` 上读取页面标题、表格正文与表格列头的计算字号
- **THEN** 依次为 24px / 20px / 16px（全局三档刻度，试点未单独覆盖字号）
- **AND** 页面不存在只为该页生效的字号覆盖

#### Scenario: No synthetic bold on the pilot page

- **WHEN** 在 `/tasks` 上检查 `font-weight: 700` 与 `800` 的文本节点
- **THEN** 其 `font-synthesis` 计算值为 `weight`，与全站口径一致（不局部设为 `none`）
- **AND** 不存在局部关闭合成加粗的作用域

#### Scenario: KPI strip sizes follow the owner's spec

- **WHEN** 打开 `/tasks` 读取状态条的计算样式
- **THEN** 图例文字为 16px / 700
- **AND** 指标标签为 20px，指标主数值为 32px
- **AND** 状态条内不再渲染任何 KPI 大卡片

#### Scenario: Pilot fonts come from the shared card font layer

- **WHEN** 检查 `/tasks` 上卡片标题实际生效的 `@font-face` 来源
- **THEN** 卡片标题的字体由 `shared/styles/card-fonts.css` 声明的三款家族提供
- **AND** 试点样式文件内不出现 `@font-face`

#### Scenario: Table body renders in the platform harmony font

- **WHEN** 读取 `/tasks` 表格正文单元格与列头的计算 `font-family`
- **THEN** 首族均为 `HarmonyOS Sans SC`
- **AND** 不使用手写体家族（`TaskPilotNaipao` / `TaskPilotChinese`）

## REMOVED Requirements

### Requirement: 任务清单展示任务结果占比

**Reason**: 页面已不再渲染环形占比图与数量柱状图；四类结果的占比与计数改由一条状态条承担，环形图与柱图会再次把数据表挤到首屏之外。

**Migration**: 四类结果的段宽与图例计数由 `ai-task-zone-workbench` 的状态条要求 + 本能力「任务清单展示五项任务统计」承接；环形图与数量柱状图不再提供，历史截图仅作参考。

### Requirement: 任务清单按智能体展示任务柱状图

**Reason**: 页面已不再渲染该图（`TaskCountBars.vue` 全仓零引用），且本变更把概览收成一条状态条，每个智能体一张柱图会再次挤掉数据表首屏。

**Migration**: 按智能体的结果拆分在 P2「分析」抽屉中重建；在那之前，按智能体的结果只可从任务列表的工作流筛选与智能体维度间接读出，不提供图形。
