## Purpose

定义「AI任务」侧栏组四页（任务清单 / 用例管理 / BUG 单 / 测试报告）共用的工作台骨架与控件口径：页头主操作、单条状态条、单工具条、底栏分页、动作列吸附与列预算，以及「视觉值只来自令牌层」的落地约束，使四页读起来是同一套语言。

## ADDED Requirements

### Requirement: AI 任务区四页共用工作台骨架

「AI任务」组四页（`/tasks`、`/cases`、`/bugs`、`/reports`）MUST 采用同一骨架，自上而下五段：**页头 → 状态条 → 工具条 → 数据区 → 底栏分页**。页头 MUST 承载标题与一句话副标题；页面的主操作（新建任务、新建项目、同步类动作除外）MUST 位于页头右侧的 actions 位。骨架 MUST NOT 出现第二条工具带，MUST NOT 把分页控件放在数据区上方，MUST NOT 在页头与数据区之间再插一条纯装饰分隔带。

状态条与工具条 MUST 各占一行；窗口变窄时 MUST 整体换行，MUST NOT 让控件重叠或互相遮挡。

#### Scenario: 四页骨架一致

- **WHEN** 依次打开 `/tasks`、`/cases`、`/bugs`、`/reports`
- **THEN** 四页都出现「页头 / 状态条 / 工具条 / 数据区 / 分页」五段
- **AND** 每页只有一条工具条，且分页位于数据区下方

#### Scenario: 主操作在页头

- **WHEN** 查看 `/tasks` 与 `/cases` 的页头
- **THEN** 「新建任务」与「新建项目」出现在页头右侧
- **AND** 工具条内不再出现主操作按钮

#### Scenario: 窄屏换行不重叠

- **WHEN** 把窗口收窄到 1180px
- **THEN** 工具条内的筛选控件整体换行
- **AND** 任何控件不与相邻控件重叠

### Requirement: 状态条以共享件呈现

四页的概览 MUST 由同一个共享状态条组件呈现，MUST NOT 各自用大卡片拼统计。状态条 MUST 包含：一条 100% 宽的比例条、右侧的关键指标（1–3 项）、以及图例；图例 MUST 以「名称 + 计数」呈现，MUST NOT 只给百分比而不给计数。

比例条 MUST 由数据驱动，段宽按各类计数分配，段色 MUST 取语义令牌：成功 `--c-device`、失败 `--c-runner`、中断 `--c-workflow`、取消 `--c-report`、待处理 `--c-element`、已忽略 `--app-offline`。计数为 0 的类别 MUST NOT 画段，但 MUST 仍以「名称 0」出现在图例中。

同一个数字 MUST NOT 在状态条内出现两次。加载期间 MUST 渲染骨架占位，MUST NOT 画出全满或全空的假比例条；没有任何数据时 MUST 显示空态文案，MUST NOT 渲染假段。

#### Scenario: 四类计数与比例

- **WHEN** 任务库中成功 24、失败 12、中断 3、取消 1
- **THEN** 状态条比例条按 24:12:3:1 分段
- **AND** 图例给出四项「名称 + 计数」，右侧给出成功率 66.7%

#### Scenario: 零值类别保留在图例

- **WHEN** 某一类计数为 0
- **THEN** 比例条不为该类画段
- **AND** 图例仍列出该类并显示 0

#### Scenario: 加载与空态不画假比例

- **WHEN** 统计尚未返回，或返回的各类计数全为 0
- **THEN** 加载期显示骨架占位；空数据时显示空态文案
- **AND** 不渲染任何比例的假段

### Requirement: 列预算与首屏行数

数据表 MUST 整表放得下：在 1600×1000 视口下 MUST NOT 出现横向滚动，MUST NOT 因列宽超出而遮挡任何一列。动作列 MUST 吸附在表格右侧，横向滚动或列宽压缩时都 MUST 可见。

列表 MUST NOT 承载只读细节列（附件名、耗时、费用、文件路径等）；这些字段 MUST 移入详情页或抽屉，列表只保留身份、主体、状态、关联、时间五类中的必要列。目标首屏可见行数（1600×1000）：任务清单与测试报告 MUST 不少于 8 行，BUG 单 MUST 不少于 8 行。

#### Scenario: 任务表不出横向滚动

- **WHEN** 打开 `/tasks`，视口 1600×1000
- **THEN** 表格内容的横向宽度不超过容器
- **AND** 最右侧的动作列完整可见

#### Scenario: BUG 首屏行数

- **WHEN** 打开 `/bugs`，视口 1600×1000，且存在 10 条以上数据
- **THEN** 首屏可见的数据行不少于 8 行

### Requirement: 视觉值只来自令牌层

本能力的全部新增视觉值（颜色、字号、字重、行高、间距、圆角、描边宽度、阴影、动效、尺寸）MUST 先登记到 `shared/styles/tokens.css` 或 `shared/styles/tokens/*.css`，再在组件与模块样式里以 `var()` 消费。`modules/**` 与 `shared/components/**` MUST NOT 出现上述类别的字面量，MUST NOT 自行声明令牌真值。

新增颜色 MUST 同时登记到 `frontend/tests/token-values.json`，MUST NOT 只写进样式文件。令牌文件的写入 MUST 遵守模块作用域：模块令牌写在 `shared/styles/tokens/{module}.css` 并以该模块页根类为作用域，共享组件的令牌写在 `tokens.css` 并以 `--comp-` 前缀命名。

验收以 `npm run lint:styles` 为硬门禁，输出 MUST 为 0 处。

#### Scenario: 新增视觉值先登记

- **WHEN** 页面需要一个现成令牌未覆盖的新尺寸或新色值
- **THEN** 先在该模块的令牌文件登记该项，再在样式里以 `var()` 使用
- **AND** 模块样式文件内不出现该值本身

#### Scenario: 共享件不写字面量

- **WHEN** 检查共享状态条组件的样式
- **THEN** 其颜色、间距、圆角、阴影均以 `var(--comp-stat-*)` 或平台令牌引用
- **AND** 不存在十六进制色值、裸 px 间距或裸阴影

#### Scenario: 令牌门禁通过

- **WHEN** 运行 `npm run lint:styles`
- **THEN** 退出码为 0，输出 0 处违规
- **AND** 新增色值已在 `frontend/tests/token-values.json` 登记
