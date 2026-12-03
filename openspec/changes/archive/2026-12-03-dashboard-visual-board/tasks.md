## 1. 后端契约（先落地，向后兼容）

- [x] 1.1 `apps/dashboard/views.py` 的 `_build_stats_payload()` 把模型计数提到 `operator` 分支之外：`payload["models"] = {"total": counts["models"]}`，`ops` 只留 `users`；验证：以普通用户与运营两个身份请求 `/api/dashboard/stats/`，普通身份有 `models.total`、无 `ops`，运营身份两者都有且 `ops` 只有 `users`
- [x] 1.2 `apps/dashboard/serializers.py` 增加顶层 `models` 定义并接到 `@extend_schema`；验证：`python -m pytest -c tests/pytest.ini -m "unit or integration" -k dashboard` 通过，且 `/api/schema/` 能展开 `models.total`
- [x] 1.3 契约校验测试补 `models`（键恰为 `total`、两种身份都存在且相等、普通身份仍无 `ops`）；验证：契约测试用例首次运行时对旧实现失败、对新实现通过
- [x] 1.4 前端 `shared/types/dashboard.ts` 的 `DashboardRawData` / `DashboardStats` 加 `models: { total: number }`，`useDashboardStats` 完成映射（缺省 0）；验证：`cd frontend && npm run typecheck` 通过

## 2. 区块序号组件

- [x] 2.1 新增 `shared/components/OrdinalMark.vue`：移植 `engines/ae_harness/event/render.py` 的 10 条 glyph path、红/蓝两段 `linearGradient`、`feTurbulence` + `feDisplacementMap` 滤镜与 `.ord-soft/.ord-ink` 描边宽度；`defs` 的 id 用 `useId()` 加唯一后缀，`url(#…)` 同步；**不移植** `.caret`/`_CARET`；验证：页面渲染 `01/02/03` 三个实例，DOM 中渐变与滤镜 id 各不相同，且不出现 `▸`
- [x] 2.2 组件单测：`value` 为 1 时渲染 `01`、99 时渲染 `99`、0 与 100 被夹到合法区间；`aria-label` 含序号；验证：`cd frontend && npm test -- OrdinalMark` 通过
- [x] 2.3 降级：`prefers-reduced-motion` 下不额外动画；窄屏（`< 900px`）保留数字但可切纯色描边；验证：1440 / 1280 / 1024 / 820 四档截图确认五卡 5→2 列、序号列收成单列且数字仍可读；**已知边界**：390px 时全局侧栏（约 230px 固定宽）不收起，内容区仅剩 130px，`/tasks`、`/devices` 同样是坏的，属 app shell 问题，不在本变更范围

## 3. 图表组件

- [x] 3.1 `ModelLineChart.vue` 增两个可选 props：`stack?: boolean`（token 序列渲染为堆叠柱，不再画线）与 `cost?: number[]`（渲染右纵轴 + 虚线费用折线）；不传时行为与现状一致；验证：现有「近 7 日 Token 与费用」用法不传新 props 时截图与改动前一致
- [x] 3.2 新增 `components/CategoryBarChart.vue`：单系列分类柱，支持 `labels`、`values`、`yFormat`、`onBarClick`；验证：单测断言传入 6 项时渲染 6 根柱，点击第 2 根回调得到对应 index
- [x] 3.3 块 02 周图接入：`stack: true` + `cost` 右轴 + 图例为模型名；翻周控件渲染为 `disabled` 且不绑定切换逻辑；验证：页面上两个翻周按钮均为禁用态，点击后横轴标签不变

## 4. 页面重排

- [x] 4.1 重写 `index.vue` 模板：页头（仅图标砖 + 标题，去掉 `:subtitle`）→ 通栏五卡 → 三行台账（左列序号 + 名称，右列主视图）→ 删除底部状态条；验证：页面上找不到副标题文案与「最近更新 / 系统状态」，且不再出现章节头
- [x] 4.2 重写 `DashboardView.style.css`：删 `.doc-section--board` / `.chapter-head` / `.subhead` / `.chip` 全部规则，新增台账网格、行分隔线、标签列与控制台宽度下的响应式降级；验证：`cd frontend && npm run lint:styles` 通过，且样式文件中无残留选择器
- [x] 4.3 指标卡白底去阴影（令牌先行）：`tokens/dashboard.css` 写 `--app-bg-card: #ffffff` / `--comp-card-bg` 重绑 / `--comp-kpi-tilt: 0deg`；`KpiCard` 的 `--card-bg` 改读 `--comp-card-bg`；页面 CSS 只留 `box-shadow: none` 几何覆盖；验证：门禁全绿 + 浏览器实测 `--comp-card-bg` 链路得 `rgb(255,255,255)`（仅覆盖 `--app-bg-card` 得旧色，故必须重绑别名）
- [x] 4.4 指标卡组内容换血：五卡改为在线设备 / 平台助手 / 平台工作流 / 运行中任务 / 模型配置（值取 `stats.models.total`），删除任务数量卡与运营配置子组；验证：页面出现这五张卡且不存在「任务数量」
- [x] 4.5 模型配置卡只读态：非运营时不绑定 `router.push`、去掉可聚焦与可点击形态、以不透明度标注不可用；验证：切普通用户点该卡不跳转、不出现 403 空白页；运营点击进入 `/ops/model-configs`
- [x] 4.6 块 01 接入 `CategoryBarChart`：数据取 `stats.cases.breakdown`，每页 6 个、`‹ ›` 翻页、标题右侧「共 N 条」取 `cases.total`、点柱跳 `/cases/projects/{id}`；验证：10 个项目时首屏 6 根柱且出现翻页，点第 2 根进入对应项目 URL
- [x] 4.7 块 02 五张小卡：总用量 / 总费用 / 输入 / 输出 / 平均缓存命中率，每卡两行（累计 + 今日），币种切换只挂在总费用卡；数值墨色、标题用手写体；验证：切币种后仅费用数值与单位变化，库存口径不变
- [x] 4.8 块 03 空态：主视图渲染「数据待接入」并说明所缺字段（`charts.workflow_progress`），下方接最近动态（最多十条、不内部滚动、保留「查看历史」）；验证：块 03 不出现按日期柱图，最近动态满十条时一屏可见
- [x] 4.9 删除被替代的组件与引用：`TrendBarChart.vue`、`TodayUsageChart.vue`、`TaskResultPanel.vue`、`PartNumber.vue` 及 `index.vue` 中对应 import 与 `DashboardView.logic.ts` 里的 `executionChart` / `recentTasks` 派生；验证：`npm run typecheck` 无未使用符号，`rg "TrendBarChart|TaskResultPanel|PartNumber|TodayUsageChart" frontend/src` 无命中

## 5. 验收

- [x] 5.1 前端闸门全绿：`cd frontend && npm run lint:styles && npm run typecheck && npm test`；验证：三条命令均退出 0
- [x] 5.2 后端闸门全绿：`python manage.py check`、`ruff check`、`python -m pytest -c tests/pytest.ini -m "unit or integration" -k dashboard`；验证：均通过
- [x] 5.3 对照原型逐项核对 `temps/dashboard-kanban-proto.html`：页头只有标题、五卡白底无阴影、三行序号 01/02/03、块 02 一张周图 + 翻周置灰、块 03 空态、无底部状态条；验证：`temps/shots/proto-1440.png` 与 `desktop-1440/mid/bottom` 并排比对，差异仅为用户后续显式要求（去图标砖、卡名居中、标题移到块上方、删说明行、换产品底色）
- [x] 5.4 归档前更新被改能力的 `Purpose` 段（`openspec/specs/dashboard-chapter-boards`（将被移除）、`dashboard-case-project-cards`、`dashboard-ai-usage`、`dashboard-trend-charts`、`dashboard-ops-overview`），避免正文与 Purpose 互相矛盾；验证：`openspec validate dashboard-visual-board --strict` 通过且各 spec 的 Purpose 不再描述卡片 / 章节
- [x] 4.10 指标卡去掉图标砖、卡标题居中并把字号升到 --app-size-xl；运行中活点改为绝对定位，不再挤占标题居中；验证：页面五张卡无图标、标题水平居中，kpi-card__title 计算字号为 24px
- [x] 4.11 区块名称从左侧标签列移到内容区顶部（左列只留序号），区块标题用鸿蒙字体 --app-size-lg；块 03 改名「助手任务与活动记录」；验证：三块标题都在图表上方、核对计算字体为 App Sans，左列只有 01/02/03
- [x] 4.12 字体口径收口：图表与卡片用手绘（图表内文字、图表小标题、卡名、AI 小卡累计/今日），其余用鸿蒙；AI 卡名居中；验证：tape-card__meta 计算字体为 App Hand，区块标题与说明为 App Sans
- [x] 4.13 币种切换从「总费用」卡移到「AI 用量」标题旁；验证：五张小卡内不再有按钮，标题行出现唯一币种按钮，点击只改显示
- [x] 4.14 用例库柱状图在每根柱顶标出数量（零值也标 0），不再只靠悬停；验证：切换翻页后每根柱上方都出现数字，零值柱显示 0`r
- [x] 4.15 块 01 去掉「用例库分布」小标题与「横轴＝…」说明行（保留右侧用例总数与翻页），柱顶数值字号由 16 提到 20；验证：块 01 只有「平台测试用例数量」一个标题，柱顶数字明显大于坐标轴文字
- [x] 4.16 用例库柱图字号分三档：横轴分类名 20px、纵轴刻度 18px、柱顶数值 20px，均在 categoryBar.ts 显式设定；验证：单测断言三处 fontSize 分别为 20 / 18 / 20，且不依赖 CARD_FONT_SIZE 默认值
- [x] 4.17 「共 N 条」与页码「1 / 2」改为手绘字体（--app-font-card-title），翻页按钮仍为正文；验证：两处计算字体为 App Hand，‹ › 为 App Sans
- [x] 4.18 块 02 字号收口：区块标题「AI 用量」24px 手绘、币种按钮 20px 手绘、卡名 20px、累计/今日 18px、数值 20px 青色、图例 18px；图表小标题 18px 黑、说明行 18px 灰；验证：各元素计算字号分别为 24/20/20/18/20/18 与 18/18，数值颜色为 teal
- [x] 4.19 块 03 收口：区块标题 24、图表小标题 18 黑、说明行 18 灰、最近活动标题 24、查看历史按钮 18；活动条目主文案降为 16 并改鸿蒙，状态改为标题右侧彩色标签（成功绿 / 失败红），状态取自接口 status 字段；验证：platform_activities 返回 status、条目无第二行「状态: …」、标签颜色与状态对应
- [x] 4.20 AI 卡数值拆成「数字 + 单位」两段：数字用卡片数字字体并着青色、单位用手绘并着紫色，两段间留 `--app-space-xs` 间距，同为 20px；费用卡数值前置 ¥ / $ 并随币种切换；验证：DOM 中 tape-card__number 计算字体为 App Num、tape-card__unit 为 App Hand，切币种后符号变化
- [x] 4.21 图表说明行（「横轴＝… · 图例＝…」）改为手绘字体；每日费用的折线、圆点与图例改为红色（CHART_COST_LINE）；验证：两处说明行计算字体为 App Hand，周图费用线为红色虚线
- [x] 4.22 「查看历史」按钮改为手绘字体 18px；验证：按钮计算字体为 App Hand、字号 18
- [x] 4.23 费用折线由红改为赭橙 #b2710c（CHART_COST_LINE），与失败态红色区分；验证：周图费用线与圆点为赭橙，lint:styles 仍通过
- [x] 4.24 周图悬停提示分色：模型名墨色、token 数青色 #14857c、费用赭橙 #b2710c，并给 token 补 token 单位；验证：悬停任一天时三色可辨、lint:styles 通过
- [x] 4.25 周图图例字号 18 → 20；验证：图例文字计算字号为 20，lint:styles 通过
- [x] 4.26 令牌归位：--dash-title/--dash-text/--dash-meta 与新增 --app-value-number/--app-value-unit 移入 tokens/dashboard.css，页面 CSS 只留 var() 消费；验证：门禁批次 3/5 通过，页面 CSS 内不再声明形状别名
- [x] 4.27 块 03 真实图表：后端新增 ai_workflow_progress()（按工作流聚合，done=completed/success、running=running/pending，空 workflow_id 排除，取 done 倒序前 6）、charts.workflow_progress 进 payload 与 serializer；前端新增 WorkflowProgressChart 与 helpers/workflowProgress.ts，块 03 无数据时仍走空态；验证：后端 20 例通过、前端 64 例通过、接口返回按工作流分组的数组
- [x] 4.28 查询预算随新增聚合 +2（工作流聚合 1 条 + 存在工作流任务时才执行的取名查询 1 条）：空数据普通身份 15 / 运营身份 16，存在工作流任务 16 / 17，并同步契约测试的 charts 键集合含 workflow_progress；验证：新用例 test_stats_stays_within_query_budget_when_workflow_tasks_exist 覆盖 worst case，tests/dashboard 全绿
- [x] 4.29 间距松绑：AI 小卡内距 16/8 → 24/16、行距 4 → 8；活动行下距 16 → 24、左缩进 30 → 34、内容行距 4 → 8
- [x] 4.30 底部空白收口：.board / .ledger / 最后一块行 / 块体 / 图表面板串成 flex 高度链，块 03 的图表吸收剩余高度，页面不再在末尾留一段空白；验证：视口变高时块 03 图表跟着变高，块 01/02 不被拉伸
- [x] 4.31 按 OCR 评审修 10 条：门禁脚本 2 条（\bclass=" 误匹配 :class="、页根覆盖可空过）+ 8 条 low（卡标题 lex: 0 1 auto、hover 收窄到 .is-clickable、状态标签查表防原型链、.chart-panel 高度口径统一为面板 min-height、空态隐藏「共 0 条 / 1/1」、PROJECTS_PER_PAGE 与 costFxDivisor 正名、图表字号 20/18 收进 chartFont.ts 常量）；验证：	ypecheck + 六批门禁 + 全量 105 文件 649 例通过
- [x] 4.32 删除无人消费字段：响应去掉 ops（含 users）、charts.execution、charts.today_usage、execution_summary、ecent_tasks；连带删 i_task_daily_execution / i_today_usage_slots / i_task_execution_summary / i_recent_tasks / _day_labels、5 个 serializer、_platform_counts 的 operator 分支与 _stats_key 的 operator 维度；前端删 5 个类型 + 相关 fixture；规格删「今日用量按小时返回」需求与整个 dashboard-ops-overview 能力，统计响应字段 改 11 键；验证：后端 16 例、前端 105 文件 649 例、门禁与 alidate --strict 全绿
- [x] 4.33 拉开「AI 用量」标题行与五张小卡的间距（.block-title-row 下边距 4 → 24）；验证：浏览器实测标题行底到卡顶 24px，lint:styles 通过
- [x] 4.34 拉开块 03 图表与「最近活动 / 查看历史」的间距（.activity-timeline 加 margin-top: var(--app-space-lg)）；验证：浏览器实测图表面板底到「最近活动」标题 24px
- [x] 4.35 最近活动行改为「时间 → 任务 → 状态」一体式：[时间] 移到任务文案之前、状态胶囊其后，历史弹窗同步（格子 uto 1fr auto）；时间降为常规字重次要色 + 等宽数字；验证：浏览器截图确认每行为一个整体、时间居左、任务与胶囊紧随
- [x] 4.36 台账收口：.ledger 补下边框（内容结束处一条横线），并去掉 .activity-timeline 的 height: 100%（它把块 03 撑出约 320px 空白）；验证：实测 doc-body 滚动高度 2047 = 内容 + 24px 内边距，末行底边即横线，线下列表无残留空白
- [x] 4.37 AI 小卡数值改为深蓝色（--app-value-number: var(--color-blue-27)），单位仍为紫色；验证：计算色 gb(26, 66, 111)、单位 gb(151, 65, 176)，白底对比度约 10:1
- [x] 4.38 时间轴轨道移到圆点左侧并改天蓝色（--color-blue-68）：条目标题左内距 34→40，圆点 left: 10px，轨道 left: 0；同时修掉活动规格里被控制字符吃掉的 ailed / unning 文案，并补一条「轨道 · 圆点 · 时间 · 标题 · 状态」排布需求；验证：实测轨道 376–378、圆点 386–400 不重叠，轨道色 gb(96, 165, 250)，alidate --strict 通过
- [x] 4.39 状态标签加粗描边（1px→2px）并补前置符号：成功 ✓（绿）、失败 ✕（红）、进行中 ⟳、已中断 ⏸、已取消 ⊘、未执行 ○（符号 ria-hidden）；中性标签描边改 color-mix(ink 32%) 免得像黑框；同步改单测与规格（新增「状态标签带前置符号与两像素描边」需求）；验证：计算描边 2px、图标色 gb(45,122,49) / gb(178,56,56)，dashboard 90 例通过
- [x] 4.40 最近活动顺序改为「轨道 · 时间 · 圆点 · 标题 · 状态」：圆点由绝对定位改为行内等宽元素，移到时间之后；条目左内距 40→14；验证：实测轨道 376–378、时间 390–523、圆点 531–545、标题 553–690、状态 698–759，顺序与间距正确
- [x] 4.41 轨道改挂到时间右边缘（.timeline-item__time::after，left: 100% + 8px，上下伸出以跨行连成虚线），圆点跟随其后；顺序变为「时间 · 轨道 · 圆点 · 标题 · 状态」，并删掉原独立的 __line 元素与 padding-left；验证：实测时间 376–509、轨道约 517、圆点 529–543、标题 551–688，虚线跨行连续
- [x] 4.42 下线最近活动的垂直轨道虚线：删掉 .timeline-item__time::after 与残留的 __line 元素，顺序变为「时间 · 圆点 · 标题 · 状态」；单测改为断言无轨道线；验证：DOM 内 __line 0 个、::after content 为 none，dashboard 90 例通过
- [x] 4.43 圆点与任务文案之间加宽到 16px（圆点补 margin-right: var(--app-space-sm)，叠加头部 8px 行距）；验证：实测圆点右边缘 543、文案左边缘 559，间距 16px
