# ai-assistant-workbench Specification

## Purpose
把平台助手入口做成聊天优先的工作台：默认选助手开聊，配置收进第二个模式，同一页面切换，页头只放标题。

## Requirements

### Requirement: 工作台默认聊天模式并支持同页切换

`/ai-assistant` MUST 默认展示聊天模式；`?mode=config` MUST 展示配置模式。模式切换 MUST 在同一页面完成，MUST 用查询参数表达当前模式，模式切换本身 MUST NOT 新增页面层级。刷新或直接访问带 `mode=config` 的地址 MUST 恢复到配置模式。助手的新建与配置 MUST 进入独立的 L2 配置页（见 `ai-assistant-config-page`），MUST NOT 以弹窗打开；这不改变聊天/配置模式切换的同页约束。

#### Scenario: 默认进入聊天

- **WHEN** 用户打开 `/ai-assistant`
- **THEN** 页面处于聊天模式
- **AND** 不出现配置模式的工作流区

#### Scenario: 刷新保持配置模式

- **WHEN** 用户切换到配置模式并刷新
- **THEN** 页面仍处于配置模式
- **AND** 地址带 `mode=config`

#### Scenario: 新建助手进入配置页

- **WHEN** 助手作者在配置模式点「新建助手」
- **THEN** 路由进入 `/ai-assistant/assistants/new`
- **AND** 不出现助手配置弹窗

### Requirement: 聊天模式只提供选助手开聊

聊天模式 MUST 列出当前可见的助手，卡片 MUST 只提供「对话」动作，MUST NOT 提供配置、发布、新建或工作流动作。点击「对话」MUST 进入该助手既有的对话页。

#### Scenario: 从聊天模式开聊

- **WHEN** 用户在聊天模式点击某位助手的「对话」
- **THEN** 进入 `/ai-assistant/{assistant_id}/chat`
- **AND** 带上助手名与笔色参数

#### Scenario: 聊天模式不出现配置动作

- **WHEN** 用户处于聊天模式
- **THEN** 卡片上没有「配置」「发布」按钮
- **AND** 不渲染工作流区

### Requirement: 配置模式保留助手、工作流与入口

配置模式 MUST 展示助手区与工作流区，并对助手作者保留「新建助手」「新建工作流」入口。非作者 MUST NOT 看到这些写入口。新建/编辑助手 MUST 进入独立 L2 配置页（见 `ai-assistant-config-page`）；工作流新建/编辑 MUST 继续复用现有工作流编辑弹窗。评测入口 MUST NOT 再出现——评测能力已退役。

#### Scenario: 作者进入配置模式

- **WHEN** 助手作者切换到配置模式
- **THEN** 看到助手卡、工作流区与两个入口
- **AND** 点「新建助手」进入新建助手配置页
- **AND** 点「新建工作流」打开现有工作流编辑弹窗

#### Scenario: 普通用户进入配置模式

- **WHEN** 非作者切换到配置模式
- **THEN** 只看到只读助手与工作流
- **AND** 不出现新建、评测、发布入口

#### Scenario: 评测入口不再出现在配置模式

- **WHEN** 助手作者进入配置模式
- **THEN** 工具栏不含「评测」入口

### Requirement: 页头只放标题，模式切换在正文工具条

页头 MUST 只显示「平台助手」图标与标题，MUST NOT 放模式切换或新建类按钮；模式切换 MUST 位于正文顶部工具条。

#### Scenario: 页头没有动作

- **WHEN** 用户打开工作台
- **THEN** 页头只有图标与「平台助手」
- **AND** 模式按钮在标题下方

### Requirement: 页面使用白纸底

工作台页面 MUST 使用白色纸面作为底色，MUST NOT 修改全局纸色 token；卡片与页头 MUST 保持现有墨线与硬阴影语言。

#### Scenario: 白底只作用于本页

- **WHEN** 用户进入 `/ai-assistant`
- **THEN** 页面底色为白
- **AND** 其它模块的纸色不变
