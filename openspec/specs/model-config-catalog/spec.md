# model-config-catalog Specification

## Purpose

定义平台级模型目录：模型来源与连接参数集中登记，助手、知识库检索与选择面只读消费，删除由目录接口自身按引用关系拒绝，避免模型配置继续与助手、检索模块耦合。

## Requirements

### Requirement: 平台模型目录集中登记模型来源与连接参数

系统 SHALL 由独立于助手的平台模型目录保存每条模型配置的 `provider`、`api_key_env`、`api_protocol`、`model_name`、`model_kind`、`voice`、`dimensions` 与 `base_url`。目录 MUST NOT 保存密钥明文，只保存密钥环境变量名；同一 `api_key_env` 与 `model_name` 的组合 MUST NOT 重复。

#### Scenario: 登记一条模型配置

- **WHEN** 运营提交合法的厂商、密钥环境变量名、模型名与连接参数
- **THEN** 模型目录保存该记录并返回完整字段
- **AND** 响应中只有密钥环境变量名，没有密钥明文

#### Scenario: 重复模型被拒绝

- **WHEN** 运营提交与既有记录相同的密钥环境变量名与模型名
- **THEN** 保存被拒绝并给出可读原因
- **AND** 目录中仍只有一条该组合

### Requirement: 模型目录仅运营可写且提供发现能力

`/api/model-configs/` SHALL 提供列表、新建、修改、删除与 discover。写操作 MUST 仅运营可执行，非运营 MUST 返回 403。列表 MUST 返回全部模型配置；discover MUST 只返回厂商实际可用的模型名，MUST NOT 返回密钥明文。上述路径 MUST 以 `/` 结尾。

#### Scenario: 运营维护模型目录

- **WHEN** 运营新建、修改或删除一条模型配置
- **THEN** 操作成功并在列表中反映
- **AND** 新建响应不包含密钥明文

#### Scenario: 非运营写操作被拒绝

- **WHEN** 非运营账号提交新建、修改或删除模型配置
- **THEN** 返回 403
- **AND** 模型目录不变

#### Scenario: 发现厂商可用模型

- **WHEN** 运营对一条模型配置请求 discover
- **THEN** 返回该厂商当前可用的模型名列表
- **AND** 响应不包含密钥明文

### Requirement: 模型删除由目录接口按引用关系拒绝

模型配置被助手或知识库检索配置引用时，删除 MUST 被模型目录接口拒绝并给出可读原因，MUST NOT 级联删除引用方，也 MUST NOT 要求调用方先自行检查引用。未被任何助手或检索配置引用的模型 MUST 可以删除。

#### Scenario: 被助手引用时不能删除

- **WHEN** 运营删除一条仍被助手引用的模型
- **THEN** 删除被拒绝并指出仍被助手使用
- **AND** 该模型与助手都保持原样

#### Scenario: 被检索配置引用时不能删除

- **WHEN** 运营删除一条仍被知识库检索配置引用的向量模型
- **THEN** 删除被拒绝并指出仍被检索配置使用
- **AND** 该模型与检索配置都保持原样

#### Scenario: 无引用时可以删除

- **WHEN** 运营删除一条没有被任何助手或检索配置引用的模型
- **THEN** 删除成功
- **AND** 其它模型配置不受影响

### Requirement: 配置面与使用面分离

运营在维护助手或模型目录时 MUST 可选择任意可用的 chat 模型，不受使用名单限制。使用名单只约束普通用户的主动模型选择，MUST NOT 限制运营的配置操作。

#### Scenario: 运营配置助手时可选任意 chat 模型

- **WHEN** 运营为助手选择一个未写入自己名单的 chat 模型
- **THEN** 选择被接受并保存
- **AND** 不需要先修改使用名单

#### Scenario: 普通用户仍受名单限制

- **WHEN** 普通用户请求可选模型列表
- **THEN** 只返回其名单内的模型
- **AND** 不因运营可绕过而放宽普通用户

### Requirement: 模型引用完整性与只读消费

助手与检索配置引用的模型 MUST 是模型目录中存在的记录；引用不存在的模型时保存 MUST 被拒绝且不落库。其他模块读取模型连接参数 MUST 通过模型目录的只读接口获得，读取结果 MUST NOT 包含密钥明文，只包含 `api_key_env`。

#### Scenario: 引用不存在的模型被拒绝

- **WHEN** 保存助手或检索配置时提交一个目录中不存在的模型
- **THEN** 保存被拒绝并给出可读原因
- **AND** 不写入新的引用关系

#### Scenario: 只读消费不泄露密钥

- **WHEN** 助手或检索配置通过只读接口读取模型连接参数
- **THEN** 返回厂商、模型名、地址与密钥环境变量名
- **AND** 不返回密钥明文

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
