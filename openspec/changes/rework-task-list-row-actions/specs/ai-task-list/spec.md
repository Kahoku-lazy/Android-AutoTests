## ADDED Requirements

### Requirement: 任务行只保留执行与归属列

任务清单表格 MUST 只渲染这些列：编号、工作流、用例、执行状态、设备、创建人、创建、耗时、平台费用、操作。编排、种类、附件三列 MUST NOT 出现在表头与行内。接口 MUST 继续返回 `orchestration`、`kind`、`device`、`attachment_filename` 等既有字段，MUST NOT 因删列收缩响应。设备列对没有设备的任务（目标、团队编排）MUST 显示「—」。

#### Scenario: 表头不含被删的三列

- **WHEN** 用户打开任务清单
- **THEN** 表头依次为编号、工作流、用例、执行状态、设备、创建人、创建、耗时、平台费用、操作
- **AND** 不出现编排、种类、附件

#### Scenario: 删列不改接口

- **WHEN** 请求 `GET /api/tasks/`
- **THEN** 每行仍带 `orchestration`、`kind`、`attachment_filename` 等字段

### Requirement: 任务行创建时间分两行显示

任务行的创建时间 MUST 分两行：上行 MUST 是年月日（`YYYY-MM-DD`），下行 MUST 是到秒的时刻（`HH:MM:SS`），MUST NOT 带微秒，MUST NOT 用省略号把日期或时刻裁掉。创建时间为空时 MUST 显示「—」。

#### Scenario: 一行里同时看到日期与时刻

- **WHEN** 用户查看一条创建于 `2026-12-10 15:55:42.666033` 的任务
- **THEN** 创建列上行显示 `2026-12-10`、下行显示 `15:55:42`

#### Scenario: 没有创建时间

- **WHEN** 一条任务的创建时间为空
- **THEN** 创建列显示「—」

## MODIFIED Requirements

### Requirement: 已结束任务都可以重新执行

任务清单 SHALL 在成功、失败、取消和已中断的行提供「重新执行」。待执行与执行中的行 MUST NOT 提供该操作。运行中的行 MUST 仍提供「关闭」。该操作 MUST 以图标键呈现，MUST 带可读名「重新执行」（`aria-label` 与悬浮提示），MUST 使用主操作蓝色档；MUST NOT 只在按钮上写文字。

#### Scenario: 成功和取消可以再执行

- **WHEN** 用户查看状态为成功或取消的任务行
- **THEN** 行内可见「重新执行」图标键
- **AND** 悬浮时提示「重新执行」

#### Scenario: 执行中不能重新执行

- **WHEN** 用户查看状态为执行中的任务行
- **THEN** 行内可见「关闭」
- **AND** 不可见「重新执行」图标键

### Requirement: 失败任务可打开本次运行的报告

任务行状态为 `failed` 且结果里带 `report_run` 与 `report_name` 时，任务清单 MUST 在该行提供「报告」入口，点击 MUST 直接打开本次运行生成的报告，MUST NOT 要求先进入任务详情页。该入口 MUST 以图标键呈现，MUST 带可读名「报告」（`aria-label` 与悬浮提示），MUST 使用成功绿色档，MUST NOT 只在按钮上写文字。两个行内图标键之间 MUST 留有间距。

打开方式 MUST 与报告形态一致：结果定位到报告文档时 MUST 在 `/reports` 内以 `run`、`name` 查询参数打开报告视图；定位到旧版 HTML 归档时 MUST 以只读方式打开归档。

结果里缺少任一定位时，该行 MUST NOT 显示「报告」入口，MUST NOT 报错，也 MUST NOT 留下点击无反应的空白操作。

#### Scenario: 异常中断的失败任务可打开报告

- **WHEN** 一条任务因运行中异常中断进入 `failed`，结果里带 `report_run` 与 `report_name`
- **THEN** 该行显示「报告」图标键
- **AND** 点击后进入该次运行的报告（新报告进查看页，旧报告以归档打开）

#### Scenario: 没有报告的失败任务不显示入口

- **WHEN** 一条任务在起跑前就失败，结果里没有报告定位
- **THEN** 该行不显示「报告」图标键
- **AND** 页面其余行与操作保持可用

## REMOVED Requirements

### Requirement: 任务行展示冻结的编排与种类

**Reason**: 编排、种类、附件三列不再在任务清单展示；工作流列已经承载编排与种类的辨识，附件名对行内决策没有价值。

**Migration**: 由「任务行只保留执行与归属列」取代。数据侧不动：`orchestration`、`kind`、`attachment_filename` 继续由接口返回，报告页与 BUG 单仍按冻结值展示。
