# model-config-catalog Specification

## Purpose

定义平台级模型目录：模型来源与连接参数集中登记，助手、知识库检索与选择面只读消费，删除由目录接口自身按引用关系拒绝，避免模型配置继续与助手、检索模块耦合。

## Requirements

### Requirement: 平台模型目录集中登记模型来源与连接参数

系统 SHALL 由独立于助手的平台模型目录保存每条模型配置的 `source`、`provider`、`api_key_env`、`model_name`、`model_kind`、`voice`、`dimensions` 与 `base_url`。目录 MUST NOT 保存密钥明文，只保存密钥环境变量名；同一 `api_key_env` 与 `model_name` 的组合 MUST NOT 重复。`source` MUST 指向来源预置表中存在的记录，`api_key_env` 与 `base_url` MUST 取自该来源预置，`provider` MUST 由模型类型与来源按统一规则派生。

#### Scenario: 登记一条模型配置

- **WHEN** 运营提交合法的来源、模型类型、模型名与参数
- **THEN** 模型目录保存该记录，并按来源与类型回填 `api_key_env`、`base_url` 与 `provider`
- **AND** 响应中只有密钥环境变量名，没有密钥明文

#### Scenario: 重复模型被拒绝

- **WHEN** 运营提交与既有记录相同的密钥环境变量名与模型名
- **THEN** 保存被拒绝并给出可读原因
- **AND** 目录中仍只有一条该组合

### Requirement: 模型目录仅运营可写且提供发现能力

`/api/model-configs/` SHALL 提供列表、新建、修改、删除与 discover。写操作 MUST 仅运营可执行，非运营 MUST 返回 403。列表 MUST 返回全部模型配置；discover MUST 只返回来源实际可用的模型名，MUST NOT 返回密钥明文。上述路径 MUST 以 `/` 结尾。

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
- **THEN** 返回该来源当前可用的模型名列表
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
- **THEN** 返回来源、模型名、地址与密钥环境变量名
- **AND** 不返回密钥明文

### Requirement: 模型目录承载实现参数与能力声明

每条模型配置 MUST 能保存：实现标识 `model_class`、按族校验的实现参数 `parameters`、能力声明 `input_types`、上下文窗口 `context_size`、启停状态 `enabled`。`model_kind` MUST 覆盖 `chat / tts / asr / embedding / realtime` 五类。

`model_class` 为空时 MUST 使用来源对应凭证的默认实现；非空时 MUST 属于该凭证支持的实现集合，否则保存 MUST 被拒绝。`parameters` MUST 按所选族接受官方 `Parameters` 定义的字段，未知字段 MUST 被拒绝并给出字段名。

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

- **WHEN** 运营给聊天配置提交 `top_k`（聊天族不支持）
- **THEN** 保存返回 400 并指出 `top_k` 不被支持

#### Scenario: 停用的配置不可选

- **WHEN** 运营把一条配置改为停用
- **THEN** 新建名片或检索设置时不再列出该配置
- **AND** 已引用它的名片在运行前被拒绝并提示配置不可用

### Requirement: 运行前按当前配置组装模型实例

助手对话、工作流任务、知识检索与评测 MUST 在每次使用前，用同一个入口从当前配置组装模型实例；同一行配置在不同链路 MUST 得到相同的实现类与参数。缺必需字段（如 `embedding` 缺 `dimensions`、`chat` 缺模型名）时 MUST 在组装阶段报可读错误，MUST NOT 带着半成品继续调用。

组装 MUST 复用 AgentScope 的凭证构造、模型类发现与参数类型，MUST NOT 在平台内重写一份 provider 分支表。聊天、语音与向量模型 MUST 共用同一个模型创建入口；模型实现 MUST 由来源的凭证类型、模型类型与 `model_class` 选择，聊天模型 MUST NOT 强制走 OpenAI 兼容协议，OpenAI 兼容端点由 `openai_credential` 来源自然覆盖。

#### Scenario: 两条链路得到同一实现

- **WHEN** 同一条 `source=TESTLLM`、`provider=openai`、`model_class=openai_chat` 的聊天配置分别被助手对话与工作流任务使用
- **THEN** 两处组装出的模型实现类与参数一致

#### Scenario: 缺维度在组装时报错

- **WHEN** 检索设置引用了一条没有 `dimensions` 的 embedding 配置
- **THEN** 检索启动前即报「维度缺失」，不发起模型调用

#### Scenario: 聊天按凭证类型选择原生模型类

- **WHEN** 聊天配置分别选择 DashScope、DeepSeek、Anthropic、Gemini、Ollama 或 OpenAI 兼容来源
- **THEN** 运行时分别使用对应凭证下的 AgentScope 聊天模型类
- **AND** 非密钥连接字段与 `api_key_env` 取该来源配置

#### Scenario: 语音与向量复用同一创建入口

- **WHEN** 运行时分别加载语音、向量与实时语音配置
- **THEN** 模型实例都由同一个创建入口按模型类型解析
- **AND** 向量模型使用配置中的连接参数、`model_class`、`dimensions` 与 `parameters`

### Requirement: 模型来源以凭证连接配置落库并支持维护

系统 SHALL 在数据库中保存模型来源连接配置，字段至少包含 `name`、`credential_type`、`api_key_env`、`connection` 与可用的 `kinds`；数据迁移 MUST 将既有来源转换为对应 AgentScope 凭证类型并保留连接字段。来源 MUST 可通过运营接口新增、修改与删除，MUST 按凭证 schema 校验 `connection` 字段，MUST 按凭证类模型族能力计算可用 `kinds`。只有密钥环境变量名可落库，MUST NOT 保存密钥明文。

系统 MUST 提供 `/api/model-configs/sources/` 列表、新建、修改、删除接口，仅运营可读写，返回来源逐条的 `name`、`credential_type`、`api_key_env`、`connection` 与 `kinds`；非运营请求 MUST 返回 403；接口 MUST NOT 返回任何密钥明文。仍被模型配置引用的来源删除 MUST 被拒绝。

#### Scenario: 运营读取来源列表

- **WHEN** 运营请求来源列表
- **THEN** 返回各来源的凭证类型、密钥环境变量名、非密钥连接字段与可用模型类型
- **AND** 响应不包含任何密钥明文

#### Scenario: 运营新建和修改来源

- **WHEN** 运营选择一个 AgentScope 凭证类型并提交合法的连接字段与环境变量名
- **THEN** 来源保存成功且 `kinds` 由凭证支持的模型族计算
- **AND** 引用该来源的模型配置同步更新派生连接字段

#### Scenario: 非运营维护来源被拒绝

- **WHEN** 非运营账号请求来源列表或提交来源写操作
- **THEN** 返回 403
- **AND** 数据库不变

### Requirement: 模型配置通过来源选择连接参数

模型配置的新建与修改 SHALL 以 `source` 选择接入来源；`provider`、`api_key_env`、`base_url` 等连接字段 MUST 由服务端根据来源的凭证类型派生，MUST NOT 由调用方手工提交。来源不存在、来源凭证不支持所选模型类型、`model_class` 不属于该凭证实现时，保存 MUST 被拒绝且不落库。

运行时 MUST 传递来源的凭证类型与完整非密钥连接配置，使 AgentScope 凭证按实际凭证字段构造。

#### Scenario: 按来源保存聊天配置

- **WHEN** 运营以 `source=DEEPSEEK` 保存一条聊天配置
- **THEN** 该配置落库 `provider=deepseek`、`api_key_env=DEEPSEEK_API_KEY`、`base_url=https://api.deepseek.com`
- **AND** 响应回显来源与派生字段

#### Scenario: 来源与模型类型不匹配被拒绝

- **WHEN** 运营用不支持 `realtime` 的凭证来源保存实时语音配置，或用不支持 `embedding` 的凭证来源保存向量配置
- **THEN** 保存返回 400 并指出该来源不支持该模型类型
- **AND** 模型目录不新增记录

#### Scenario: 发现模型按来源解析连接参数

- **WHEN** 运营以某个来源请求 discover
- **THEN** 系统用该来源的 `api_key_env` 与 `base_url` 发起模型列表请求
- **AND** 响应仍不包含密钥明文

### Requirement: 凭证 schema 与模型卡片目录

系统 MUST 提供运营可读的凭证目录与模型目录接口。凭证目录 MUST 返回 AgentScope 注册凭证类型的字段 schema，并标记是否需要密钥；模型目录 MUST 按来源凭证类型与模型类型返回可用模型类、模型卡片及 `parameter_schema`、`input_types`、`context_size`、`dimensions` 等元数据。目录数据 MUST 来自 AgentScope，MUST NOT 由平台硬编码模型清单或字段清单。

#### Scenario: 运营读取凭证类型

- **WHEN** 运营请求凭证目录
- **THEN** 返回 AgentScope 注册的凭证类型及非密钥字段 schema
- **AND** 标明哪些类型需要密钥环境变量名

#### Scenario: 运营读取模型卡片

- **WHEN** 运营选择来源与模型类型请求模型目录
- **THEN** 返回该凭证支持的模型类、模型卡片名与参数 schema
- **AND** 模型配置页据此渲染模型类、模型名、参数与能力
