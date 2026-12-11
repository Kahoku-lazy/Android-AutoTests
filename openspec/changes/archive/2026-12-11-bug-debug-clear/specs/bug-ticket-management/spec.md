## ADDED Requirements

### Requirement: BUG 台账可调试清空

系统 SHALL 提供 BUG 台账清空能力：`POST /api/bugs/clear/` MUST 删除全部 BUG 单并以标准信封返回删除条数 `deleted`；清空 MUST NOT 删除任务、任务媒体或报告产物。

BUG 台账 MUST 在筛选行提供「调试 · 清空」动作，未登录或台账为空时 MUST 不发起请求（无数据时按钮禁用）。点击后 MUST 先弹二次确认，确认文案 MUST 说明删除不可恢复，并 MUST 提示可用「同步历史错误」重新补录。

响应成功后，前端 MUST 清空勾选、重新拉取列表，并让「BUG 概览」计数、「BUG 分布」环形图与「BUG 归属」统计一并归零；页码 MUST 回到有效范围。

#### Scenario: 清空 BUG 台账

- **WHEN** 台账有 BUG 单，用户点「调试 · 清空」并确认
- **THEN** 接口返回 `deleted` 等于清空前的 BUG 单数
- **AND** 列表显示空态，概览计数、分类分布与归属统计全部为 0
- **AND** 任务清单与测试报告的数据不受影响

#### Scenario: 空台账不发请求

- **WHEN** 台账当前没有任何 BUG 单
- **THEN** 「调试 · 清空」处于禁用态
- **AND** 点击不会发起清空请求

#### Scenario: 取消确认不清空

- **WHEN** 用户在二次确认弹窗里点取消
- **THEN** 不发起清空请求
- **AND** 列表与统计保持原样

#### Scenario: 清空后可重新补录

- **WHEN** 用户清空台账后再点「同步历史错误」
- **THEN** 失败任务按自动登记规则重新生成 BUG 单
- **AND** 新 BUG 单编号从当前自增序列继续
