## ADDED Requirements

### Requirement: 模型目录承载实现参数与能力声明

每条模型配置 MUST 能保存：实现标识 `model_class`、按族校验的实现参数 `parameters`、能力声明 `input_types`、上下文窗口 `context_size`、启停状态 `enabled`。`model_kind` MUST 覆盖 `chat / tts / asr / embedding / realtime` 五类。

`model_class` 为空时 MUST 使用凭证的默认实现；非空时 MUST 属于该凭证支持的实现集合，否则保存 MUST 被拒绝。`parameters` MUST 按所选族接受官方 `Parameters` 定义的字段，未知字段 MUST 被拒绝并给出字段名。

`input_types` 为 `null` 时 MUST 由模型卡片推导；显式声明 MUST 覆盖卡片，用于描述自建端点与厂商目录不一致的情况。`enabled=false` 的配置 MUST NOT 被新的调用选中；被名片或检索设置引用的配置删除 MUST 仍被拒绝。

#### Scenario: 保存聊天模型的实现参数

- **WHEN** 运营在抽屉里把 `temperature` 设为 0.3、`max_tokens` 设为 2048 后保存
- **THEN** 该配置行写入 `parameters={"temperature":0.3,"max_tokens":2048}`
- **AND** 运行时组装出的模型带上这两个参数

#### Scenario: 保存语音识别配置

- **WHEN** 运营新建一条 `model_kind=asr` 的配置并填写 `language_hints=["zh"]`
- **THEN** 保存成功且族为 asr
- **AND** 该配置不会出现在聊天模型的候选里

#### Scenario: 非法实现参数被拒绝

- **WHEN** 运营给 deepseek 配置提交 `top_k`（该族不支持）
- **THEN** 保存返回 400 并指出 `top_k` 不被支持

#### Scenario: 停用的配置不可选

- **WHEN** 运营把一条配置改为停用
- **THEN** 新建名片或检索设置时不再列出该配置
- **AND** 已引用它的名片在运行前被拒绝并提示配置不可用

### Requirement: 运行前按当前配置组装模型实例

助手对话、工作流任务、知识检索与评测 MUST 在每次使用前，用同一个入口从当前配置组装模型实例；同一行配置在不同链路 MUST 得到相同的实现类与参数。缺必需字段（如 `embedding` 缺 `dimensions`、`chat` 缺模型名）时 MUST 在组装阶段报可读错误，MUST NOT 带着半成品继续调用。

组装 MUST 复用 AgentScope 的凭证构造与参数类型，MUST NOT 在平台内重写一份 provider 分支表。

#### Scenario: 两条链路得到同一实现

- **WHEN** 同一条 `provider=openai`、`model_class=openai_chat` 的配置分别被助手对话与工作流任务使用
- **THEN** 两处组装出的模型实现类与参数一致

#### Scenario: 缺维度在组装时报错

- **WHEN** 检索设置引用了一条没有 `dimensions` 的 embedding 配置
- **THEN** 检索启动前即报「维度缺失」，不发起模型调用
