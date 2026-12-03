## ADDED Requirements

### Requirement: 用例库按项目逐柱呈现

仪表盘块 01 的「平台测试用例数量」SHALL 以柱状图呈现用例库分布：横轴为当前用户可见的每一个用例项目名称，纵轴为该项目对应用例表的行数（含 0）。每个项目 MUST 恰好一根柱，MUST NOT 把多个项目合并成一根柱。柱高 MUST 取自项目 `library_kind` 对应的那一张用例表：自动化项目只计自动化表，功能项目只计功能表；MUST NOT 用两张用例表 JOIN 后求和。系统 MUST NOT 再以 Android用例、Web用例、API用例、功能业务（或语义等价的固定类型标签）作为横轴分类。用例库超过 6 个时 MUST 按页翻（每页 6 个），MUST NOT 横向滚动；块标题右侧 MUST 显示用例总数「共 N 条」，其值 MUST 等于统计响应的 `cases.total`。每根柱 MUST 在柱顶标出该项目的用例数量，零值同样标出 `0`，MUST NOT 只在悬停时才可见。

#### Scenario: 项目逐柱呈现

- **WHEN** 当前用户拥有至少一个用例项目，且仪表盘统计已成功返回
- **THEN** 块 01 的柱状图出现与项目数量相同的柱，横轴标签为项目名称
- **AND** 纵轴为各项目用例数
- **AND** 横轴不出现「Android用例」「Web用例」「功能业务」这类固定类型标签

#### Scenario: 零用例项目仍有一根柱
- **WHEN** 用户刚创建了一个尚无用例的项目，并再次打开或刷新仪表盘
- **THEN** 该项目的柱存在且高度为 0
- **AND** 横轴标签为该项目的名称

#### Scenario: 两类用例并存时只计本项目类型表

- **WHEN** 某自动化项目下同时存在 3 条自动化用例与 5 条功能用例（历史数据或后台写入造成）
- **THEN** 该柱对应数值为 3
- **AND** 数值不是两张表行数的乘积，也不是两张表之和

#### Scenario: 超过六个用例库按页翻

- **WHEN** 当前用户有 10 个用例项目
- **THEN** 首屏只绘制 6 根柱，并出现上一页 / 下一页翻页控件
- **AND** 图表区域不出现横向滚动条

#### Scenario: 三个文字层级各用一档字号

- **WHEN** 用户查看块 01 的柱状图
- **THEN** 横轴分类名为 20px、纵轴刻度为 18px、柱顶数值为 20px
- **AND** 三者各自显式设定，不依赖图表的全局默认字号 16px

#### Scenario: 总数与统计响应一致

- **WHEN** 各项目用例数之和为 804
- **THEN** 块标题右侧显示「共 804 条」
- **AND** 该数值等于统计响应的 `cases.total`

### Requirement: 柱条可进入对应项目用例表

块 01 柱状图的每一根柱 SHALL 通过激活柱条导航到该项目用例表，路径含该项目 id。系统 MUST NOT 把所有柱统一指向无项目上下文的通用 `/cases` 列表（可作为空态入口，不得作为已有项目柱的目标）。MUST NOT 再导航到文件详情或目录工作台。柱条 MUST 带可读的悬停提示，包含项目名与用例数。

#### Scenario: 点柱进入该项目

- **WHEN** 用户点击某项目对应的柱
- **THEN** 进入该项目用例表（路径含该项目 id，且不是文件详情路径）

#### Scenario: 点零值柱也进入该项目

- **WHEN** 用户点击一根高度为 0 的柱
- **THEN** 仍进入对应项目的用例表

## MODIFIED Requirements

### Requirement: Cards stay in sync with project create and delete

块 01 的柱集合 SHALL 与当前用户的用例项目集合一致：新增项目后再次加载仪表盘统计 MUST 出现对应柱；删除项目后再次加载 MUST 不再出现该项目的柱。同步 SHALL 通过既有仪表盘只读统计接口完成，MUST NOT 依赖前端在仪表盘页额外请求用例项目列表接口，MUST NOT 新增 WebSocket 写通道。

#### Scenario: New project appears after dashboard reload

- **WHEN** 用户在用例模块新建项目，随后打开或刷新仪表盘且统计请求成功
- **THEN** 块 01 的柱状图出现该新建项目的柱

#### Scenario: Deleted project card disappears

- **WHEN** 用户删除某用例项目，随后打开或刷新仪表盘且统计请求成功
- **THEN** 块 01 不再出现以该已删项目为分类的柱

### Requirement: Empty project set shows empty state without type placeholders

当当前用户没有任何用例项目时，块 01 SHALL 在其主视图位置展示空态（可引导前往用例模块），MUST NOT 渲染四张类型占位柱，MUST NOT 渲染空坐标轴。

#### Scenario: No projects

- **WHEN** 当前用户用例项目数为 0，且仪表盘可展示
- **THEN** 块 01 不出现 Android / Web / API / 功能业务分类
- **AND** 可见空态说明，并可进入用例模块

## REMOVED Requirements

### Requirement: Case KPI cards are one per case-manager project

**Reason**: 「用例项目入口卡」改为「用例库柱状图」，卡片形态与「每项目一张卡」的呈现方式不再成立；计数口径（按 `library_kind` 取单表、含 0）保留。

**Migration**: 由新增的「用例库按项目逐柱呈现」承接，计数口径原样保留，新增「每页 6 个 + 共 N 条」的呈现约束。

### Requirement: Case card enters the matching project workspace

**Reason**: 卡片不再存在，「整卡激活」的对象消失。

**Migration**: 由新增的「柱条可进入对应项目用例表」承接：柱条激活仍进入 `/cases/projects/{id}`，禁止统一指向通用 `/cases`。
