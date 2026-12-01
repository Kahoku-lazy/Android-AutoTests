# assistant-agent-config Specification

## Purpose

定义助手自身持有的 Agent 字段与配置表单：提示词、类型、模型都在新建/编辑助手时填写，只有模型是下拉选择；发布与运行以助手的模型配置为前置条件。

## Requirements

### Requirement: 助手持有 Agent 字段

`AIAssistant` MUST 保存 `system_prompt`、`agent_kind` 与 `model_config` 外键；`agent_kind` 取值为 `executor` / `verifier` / `planner`。助手 MUST NOT 再保存 `role_id`，系统 MUST NOT 保留独立的 `AIRole` / `AIRoleKind` 注册表。模型配置 MUST 指向平台模型目录中存在的记录，且 MUST 为 chat 类型。

#### Scenario: 新建助手时写入 Agent 字段

- **WHEN** 作者提交名称、系统提示词、类型与一条 chat 模型配置创建助手
- **THEN** 助手记录保存这四个字段
- **AND** 记录中不存在 `role_id`

#### Scenario: 非 chat 模型被拒绝

- **WHEN** 作者提交一条 tts / realtime / embedding 模型配置作为助手模型
- **THEN** 保存被拒绝并给出可读原因
- **AND** 不写入助手记录

### Requirement: 配置表单包含 Agent 字段组

新建/编辑助手的表单 MUST 依次包含：头像、名称、系统提示词、类型、模型配置、工具域。系统提示词 MUST 为多行文本并支持上传 Markdown；类型 MUST 以单选（radio）呈现；模型配置 MUST 是 Agent 字段组中唯一的下拉选择。工具域保持既有控件，不因本变更改成下拉。

#### Scenario: 表单字段顺序

- **WHEN** 作者打开新建助手弹窗
- **THEN** 依次看到头像、名称、系统提示词、类型、模型配置、工具域
- **AND** 模型配置是 Agent 字段组中唯一的下拉

#### Scenario: 编辑时预填 Agent 字段

- **WHEN** 作者编辑一条已有助手
- **THEN** 系统提示词、类型与模型配置按当前值预填
- **AND** 保存后列表立即反映新值

### Requirement: 模型选择按使用名单过滤

模型下拉 MUST 只返回当前作者可主动使用的 chat 模型；普通作者只看到自己名单内的模型，运营与超级管理员 MUST 不受名单限制。保存助手时 MUST 在服务端校验模型是否在当前作者的可用范围内，MUST NOT 只依赖前端隐藏选项。

#### Scenario: 普通作者只看到名单内模型

- **WHEN** 普通作者打开助手配置表单
- **THEN** 模型下拉只含其名单内的 chat 模型
- **AND** 不含名单外模型的名称与参数

#### Scenario: 提交名单外模型被拒绝

- **WHEN** 普通作者提交一个不在自己名单内的模型
- **THEN** 保存被拒绝
- **AND** 不写入助手记录

### Requirement: 发布与运行要求助手模型可用

发布助手或工作流时，系统 MUST 校验助手存在 `model_config` 且该模型仍在目录中；缺失时 MUST 拒绝发布并给出可读原因，MUST NOT 冻结空模型版本。运行绑定时 MUST 使用助手当前的模型配置；模型被删除前 MUST 被引用保护拒绝。

#### Scenario: 没有模型的助手不能发布

- **WHEN** 作者发布一条没有模型配置的助手
- **THEN** 返回 400 并说明需要先选择模型
- **AND** 不产生发布版本

#### Scenario: 被助手引用的模型不能删除

- **WHEN** 运营删除一条仍被助手引用的模型
- **THEN** 删除被拒绝并指出仍被助手使用
- **AND** 助手与模型都保持原样
