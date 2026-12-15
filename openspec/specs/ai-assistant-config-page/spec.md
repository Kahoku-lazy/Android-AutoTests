# ai-assistant-config-page Specification

## Purpose

定义平台助手新建/编辑的独立 L2 配置页：从配置模式进入、三段式字段布局、系统提示词与工具技能编辑、保存删除与回退导航。

## Requirements

### Requirement: 配置页路由与入口

配置模式中的「新建助手」「配置」 MUST 导航到独立 L2 配置页（`/ai-assistant/assistants/new` 与 `/ai-assistant/assistants/:assistantId`），MUST NOT 再打开助手配置弹窗。非助手作者 MUST NOT 看到这些写入口。聊天/配置模式切换的查询参数约束不变。

#### Scenario: 新建助手进入配置页

- **WHEN** 助手作者在配置模式点「新建助手」
- **THEN** 路由进入 `/ai-assistant/assistants/new`
- **AND** 页面不出现助手配置弹窗

#### Scenario: 卡片配置进入编辑页

- **WHEN** 助手作者在配置模式点某张卡片的「配置」
- **THEN** 路由进入 `/ai-assistant/assistants/{assistant_id}`
- **AND** 配置页表单预填该助手的既有字段

#### Scenario: 直接访问或刷新编辑页

- **WHEN** 助手作者直接打开或刷新 `/ai-assistant/assistants/{assistant_id}`
- **THEN** 页面加载并显示对应助手的配置
- **AND** 返回目标仍是配置模式列表

#### Scenario: 非作者不出现写入口

- **WHEN** 非助手作者进入配置模式
- **THEN** 卡片与工具条不出现「配置」「新建助手」写入口

### Requirement: 配置页可见回退与页面身份

L2 配置页 MUST 在正文顶部提供可见回退（返回芯片与/或可点面包屑祖先），回退目标 MUST 为配置模式列表 `/ai-assistant?mode=config`；页头 MUST 只放平台助手身份（图标与标题），MUST NOT 放回退控件。侧栏 MUST 保持单一「平台助手」入口并在配置页保持激活态。配置页 MUST NOT 再叠加「聊天模式 / 配置模式」顶栏签。

#### Scenario: 配置页显示回退

- **WHEN** 用户打开助手配置页
- **THEN** 正文顶部可见回到配置模式的控件
- **AND** 页头内没有该回退控件

#### Scenario: 回退到配置模式

- **WHEN** 用户激活返回控件或可点祖先
- **THEN** 路由进入 `/ai-assistant?mode=config`

#### Scenario: 侧栏高亮且无第二套模式页签

- **WHEN** 用户位于助手配置页
- **THEN** 侧栏「平台助手」处于激活态
- **AND** 页面内没有聊天/配置模式切换页签

### Requirement: 三段式字段布局与控件

配置页 MUST 按「身份」「系统提示词」「工具与技能」三段呈现。身份段 MUST 含头像、名称、Agent 类型与模型配置，头像 MUST 是配置表单第一个字段；Agent 类型 MUST 为单选分段控件；模型配置 MUST 只列出当前作者可用的 chat 模型。系统提示词 MUST 为多行文本，MUST 支持上传 .md 替换当前内容并可继续修改，MUST 显示行数与字数并支持页内放大编辑。工具与技能段 MUST 区分基础工具域（含预设）与技能；技能 MUST 按分组卡片呈现名称、描述与附带工具数，空分组 MUST 收敛不逐组占位；预设 MUST 只在已选基础工具域后出现；界面 MUST 说明技能自带工具会自动挂载且重复只挂一次。

#### Scenario: 三段顺序

- **WHEN** 用户打开新建或编辑助手配置页
- **THEN** 依次看到「身份」「系统提示词」「工具与技能」三段
- **AND** 身份段第一个字段是头像

#### Scenario: 类型单选与模型范围

- **WHEN** 作者切换 Agent 类型
- **THEN** 同一时间只有一个类型处于选中态
- **AND** 模型配置下拉只含当前作者可用的 chat 模型

#### Scenario: 提示词上传与放大

- **WHEN** 作者上传一个 .md 文件
- **THEN** 文件内容读入系统提示词文本域且可继续修改
- **AND** 界面显示行数与字数
- **AND** 作者可页内放大编辑提示词

#### Scenario: 技能卡片与空组收敛

- **WHEN** 技能目录只有平台技能且管理员专属、通用目录为空
- **THEN** 平台技能以卡片呈现名称、描述与附带工具数
- **AND** 空目录收敛为一行说明而不是逐个分组占位
- **AND** 未勾选任何技能时不因技能挂载工具

#### Scenario: 基础工具域与预设

- **WHEN** 基础工具域为空
- **THEN** 不出现预设控件

#### Scenario: 选择工具域后出现预设

- **WHEN** 作者选择基础工具域
- **THEN** 出现「全部 / 只读」预设且可单选切换

### Requirement: 保存、删除与未保存守卫

配置页 MUST 复用既有保存校验与接口：名称必填、模型配置与 Agent 类型必选；保存成功 MUST 返回配置模式列表。删除 MUST 只在编辑形态可见，MUST 放在危险操作区并保留工作流占用拦截与二次确认，MUST NOT 与保存按钮并排。存在未保存改动时离开配置页（返回、面包屑、路由切换、刷新/关闭）MUST 先确认，取消确认 MUST 停留在页面并保留输入。

#### Scenario: 保存成功回列表

- **WHEN** 作者填写合法内容并保存
- **THEN** 调用现有助手创建/更新接口
- **AND** 保存成功后进入 `/ai-assistant?mode=config`

#### Scenario: 必填校验

- **WHEN** 名称为空或未选择模型配置或 Agent 类型
- **THEN** 不提交并显示可读错误

#### Scenario: 删除被工作流占用拒绝

- **WHEN** 作者删除一位仍被工作流使用的助手
- **THEN** 不执行删除
- **AND** 提示中列出占用它的工作流名

#### Scenario: 取消删除

- **WHEN** 作者确认删除前取消
- **THEN** 助手保留且不发出删除请求

#### Scenario: 未保存离开确认

- **WHEN** 页面有未保存改动且用户尝试返回配置模式
- **THEN** 先弹出确认；取消后停留在配置页且已填内容保留

#### Scenario: 新建态没有删除

- **WHEN** 作者进入新建助手配置页
- **THEN** 页面不显示「删除助手」

### Requirement: 配置页加载与异常态

编辑配置页 MUST 用现有助手列表接口按助手 ID 取数，MUST NOT 为此新增接口。加载期 MUST 渲染骨架；加载失败 MUST 渲染错误态并提供重试；目标助手不在可见列表时 MUST 渲染空态并提供回配置模式入口。

#### Scenario: 加载失败可重试

- **WHEN** 助手列表加载失败
- **THEN** 显示错误态
- **AND** 点击重试会重新加载

#### Scenario: 找不到助手

- **WHEN** 路由里的助手 ID 不在当前可见列表中
- **THEN** 显示空态说明找不到该助手
- **AND** 提供回到配置模式的入口
