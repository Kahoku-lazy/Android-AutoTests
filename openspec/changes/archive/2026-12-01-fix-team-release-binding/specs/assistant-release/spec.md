## ADDED Requirements

### Requirement: 团队编排的发布版本含队长与成员

工作流发布 MUST 按编排冻结运行内容。team 编排的发布版本 MUST 含 `leader` 与 `members` 两个绑定，每个绑定 MUST 带该名片发布时的运行内容（系统提示词、Agent 类型、模型标识、模型名、厂商、工具勾选与服务地址）与助手标识、发布时显示名；每名成员 MUST 额外带发布时的成员说明。team 版本 MUST NOT 只写执行与验收两侧，也 MUST NOT 以空绑定占位。发布 team 工作流前 MUST 校验队长与全部成员名片已发布且所引用的模型仍在平台模型目录中；缺失时 MUST 拒绝发布并保留工作流为草稿。

#### Scenario: 发布 team 工作流写入队长与成员

- **WHEN** 作者发布一条队长与成员名片都已发布的 team 工作流
- **THEN** 新生成版本的 `payload` 同时含 `leader` 与 `members`
- **AND** 两者的助手标识与发布时显示名都能读回

#### Scenario: 成员说明随版本冻结

- **WHEN** team 工作流发布后，作者修改某成员的说明但不重新发布
- **THEN** 已发布版本里该成员的说明保持发布当时的正文

#### Scenario: 缺模型的成员阻止发布

- **WHEN** 一名成员名片引用的模型已被删除，作者仍点发布
- **THEN** 系统拒绝发布并给出可读原因
- **AND** 不生成新版本，工作流保持草稿

### Requirement: 解析绑定按编排返回对应形状

系统解析工作流绑定时 MUST 按该工作流的编排返回对应形状：team MUST 返回 `leader` 与 `members`，sop 与 goal MUST 返回 `executor` 与 `verifier`。team 的每名成员 MUST 带非空的成员说明。发布版本缺少该编排必需的绑定时，系统 MUST 回落到该工作流当前的实时配置，MUST NOT 把缺失当成空绑定继续启动，MUST NOT 因缺字段抛异常把任务判成平台错误。回落 MUST NOT 改写、补写或删除已有发布版本；作者下一次重新发布 MUST 生成形状正确的版本。

#### Scenario: team 任务按发布版本解析

- **WHEN** 一条 team 任务没有版本号，所属工作流已发布过，且该版本含队长与成员
- **THEN** 开跑解析得到 `leader` 与 `members`
- **AND** 每名成员带发布时的说明

#### Scenario: sop 任务仍解析两侧

- **WHEN** 一条 sop 任务按记录版本解析发布版本
- **THEN** 解析结果含 `executor` 与 `verifier`
- **AND** 不含 `leader` 或 `members`

#### Scenario: 历史坏版本回落实时配置

- **WHEN** team 工作流的发布版本只有执行与验收两侧、没有队长与成员
- **THEN** 解析回落到该工作流当前的队长与成员绑定
- **AND** 该任务开跑不再因缺少成员而失败

#### Scenario: 回落不改写发布版本

- **WHEN** 解析对一条历史坏版本发生回落
- **THEN** 该发布版本的 `payload` 保持原样
- **AND** 后续按版本号读取仍得到同一份内容
