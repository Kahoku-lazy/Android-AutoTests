# model-usage-observability Specification

## Purpose

让每一次模型调用都留下可查询的观测记录：起止时间、耗时、输入/输出/缓存 token、输入模态计数与所属模型配置，用于定位成本与「图片有没有进模型」这类问题。

## Requirements

### Requirement: 逐次调用留痕

系统 MUST 为每次模型调用写一条观测记录，包含：开始与结束时间（微秒精度）、耗时、输入/输出/缓存命中/缓存写入 token、输入模态计数（文本/图片/音频/视频/文件/思考）、模型名与实现标识、会话标识，以及失败原因。

记录 MUST 写入独立表，MUST NOT 参与计价与用量汇总；同一调用 MUST 幂等（重复写不产生第二行）。

#### Scenario: 一次调用一条记录

- **WHEN** 助手完成一次带 1 张图片的模型调用
- **THEN** 观测表新增一行，`input_modalities.image=1`、token 与响应里的 usage 一致
- **AND** `ai_usage_records` 不因这条观测新增行

#### Scenario: 失败调用也留痕

- **WHEN** 模型调用抛错
- **THEN** 仍然写一行并带错误摘要，token 为零

### Requirement: 观测不影响主流程

观测写入 MUST 异步执行，且写入失败 MUST NOT 影响模型调用结果；未注册观测 sink 时中间件 MUST 不产生额外调用。

#### Scenario: 写库失败不影响回复

- **WHEN** 观测表写入抛错
- **THEN** 对话照常返回模型输出
