## Purpose

定义平台级模型目录：模型来源与连接参数集中登记，Agent、知识库检索与选择面只读消费，删除由目录接口自身按引用关系拒绝，避免模型配置继续与 Agent、助手、检索模块耦合。

## ADDED Requirements

### Requirement: 平台模型目录集中登记模型来源与连接参数

系统 SHALL 由独立于 Agent 与助手的平台模型目录保存每条模型配置的 `provider`、`api_key_env`、`api_protocol`、`model_name`、`model_kind`、`voice`、`dimensions` 与 `base_url`。目录 MUST NOT 保存密钥明文，只保存密钥环境变量名；同一 `api_key_env` 与 `model_name` 的组合 MUST NOT 重复。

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

模型配置被 Agent 配置或知识库检索配置引用时，删除 MUST 被模型目录接口拒绝并给出可读原因，MUST NOT 级联删除引用方，也 MUST NOT 要求调用方先自行检查引用。未被任何 Agent 配置或检索配置引用的模型 MUST 可以删除。

#### Scenario: 被 Agent 配置引用时不能删除

- **WHEN** 运营删除一条仍被 Agent 配置引用的模型
- **THEN** 删除被拒绝并指出仍被 Agent 配置使用
- **AND** 该模型与 Agent 配置都保持原样

#### Scenario: 被检索配置引用时不能删除

- **WHEN** 运营删除一条仍被知识库检索配置引用的向量模型
- **THEN** 删除被拒绝并指出仍被检索配置使用
- **AND** 该模型与检索配置都保持原样

#### Scenario: 无引用时可以删除

- **WHEN** 运营删除一条没有被任何 Agent 配置或检索配置引用的模型
- **THEN** 删除成功
- **AND** 其它模型配置不受影响

### Requirement: 配置面与使用面分离

运营在维护 Agent 配置或模型目录时 MUST 可选择任意可用的 chat 模型，不受使用名单限制。使用名单只约束普通用户的主动模型选择，MUST NOT 限制运营的配置操作。

#### Scenario: 运营配置 Agent 时可选任意 chat 模型

- **WHEN** 运营为 Agent 配置选择一个未写入自己名单的 chat 模型
- **THEN** 选择被接受并保存
- **AND** 不需要先修改使用名单

#### Scenario: 普通用户仍受名单限制

- **WHEN** 普通用户请求可选模型列表
- **THEN** 只返回其名单内的模型
- **AND** 不因运营可绕过而放宽普通用户

### Requirement: 模型引用完整性与只读消费

Agent 配置、助手与检索配置引用的模型 MUST 是模型目录中存在的记录；引用不存在的模型时保存 MUST 被拒绝且不落库。其他模块读取模型连接参数 MUST 通过模型目录的只读接口获得，读取结果 MUST NOT 包含密钥明文，只包含 `api_key_env`。

#### Scenario: 引用不存在的模型被拒绝

- **WHEN** 保存 Agent 配置或检索配置时提交一个目录中不存在的模型
- **THEN** 保存被拒绝并给出可读原因
- **AND** 不写入新的引用关系

#### Scenario: 只读消费不泄露密钥

- **WHEN** Agent 配置或检索配置通过只读接口读取模型连接参数
- **THEN** 返回厂商、模型名、地址与密钥环境变量名
- **AND** 不返回密钥明文
