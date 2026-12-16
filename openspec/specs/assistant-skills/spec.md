# assistant-skills Specification

## Purpose

把平台、管理员专属与通用三类技能收进一个统一目录，按 AgentScope 官方 Skill 机制注册给助手：模型在提示词里看到技能名与描述，需要时经技能查看器读取 `SKILL.md` 正文。技能可以通过 `tools` 声明自带工具，勾选一个技能即同时获得说明与执行能力。

## Requirements

### Requirement: 技能目录与 SKILL.md 契约

技能根目录 MUST 为 `engines/backend_bridge/skills/`，其下 MUST 有 `platform/`、`admin/`、`general/` 三个类型目录。每个技能 MUST 是某个类型目录下的一个子目录，目录根 MUST 含 `SKILL.md`；其 frontmatter MUST 含非空 `name` 与 `description`。技能类型 MUST 由所在目录决定，`SKILL.md` 内部字段 MUST NOT 覆盖类型。技能名在全部类型目录内 MUST 唯一。

#### Scenario: 三类目录下的技能都被识别

- **WHEN** 平台启动并扫描技能根目录
- **THEN** `platform/`、`admin/`、`general/` 下每个含合法 `SKILL.md` 的子目录都被识别为一个技能
- **AND** 技能带名称、描述与所属类型

#### Scenario: 类型由目录决定

- **WHEN** 一个技能的 `SKILL.md` 放在 `admin/` 下
- **THEN** 该技能被识别为管理员专属技能
- **AND** 其 frontmatter 不参与类型判定

#### Scenario: 技能名重复

- **WHEN** 两个类型目录下存在同名技能
- **THEN** 只保留按扫描顺序先出现的一个
- **AND** 记录一条可读告警，另一个不被注册

### Requirement: 技能经 AgentScope 注册并可由查看器读取

技能 MUST 在创建 Agent 时经工具包的 `skills_or_loaders` 注册，MUST NOT 依赖创建后动态添加。注册后模型 MUST 能在提示词里看到技能名与描述，并可经框架自动注册的技能查看器（工具名 `Skill`）读取 `SKILL.md` 正文。技能 MUST NOT 出现在可调用工具列表里。

#### Scenario: 注册后提示词列出技能

- **WHEN** 助手注册了 `device-management` 技能
- **THEN** 该助手运行时提示词里的技能列表含 `device-management` 与它的描述

#### Scenario: 技能不是工具

- **WHEN** 查看该助手可调用工具清单
- **THEN** 清单里没有技能名
- **AND** 模型要读技能时只能调用名为 `Skill` 的查看器

### Requirement: 技能声明并自动挂载所需工具

`SKILL.md` 的 frontmatter MUST 支持 `tools` 声明，每项 MUST 含 `domain` 与 `preset`。声明的 `domain` MUST 存在于已注册工具域，`preset` MUST 是该域已有的预设；不满足时该技能 MUST 被跳过并记录可读告警，MUST NOT 出现「说明已注册但没有工具」的半成品。助手勾选某技能时，系统 MUST 自动挂载该技能声明的工具，MUST NOT 要求用户再单独勾选对应工具域。多个技能声明同一个工具时 MUST 按工具名去重，只挂载一次。助手未勾选任何技能时 MUST NOT 因技能挂载任何工具。

#### Scenario: 声明工具随技能挂载

- **WHEN** 助手勾选了声明 `device_pool`（预设 `all`）的技能
- **THEN** 运行时工具集含该域的全部工具
- **AND** 不需要用户另外勾选工具域

#### Scenario: 未知工具域导致技能被跳过

- **WHEN** 某技能的 `tools` 声明了一个不存在的域
- **THEN** 该技能不出现在可用技能列表里
- **AND** 其余技能与对话不受影响

#### Scenario: 重复工具只挂一次

- **WHEN** 两个已勾选技能都声明 `device_pool`
- **THEN** 运行时该域的工具只出现一次

#### Scenario: 未勾选技能不挂技能工具

- **WHEN** 助手没有勾选任何技能
- **THEN** 运行时工具集不含任何技能声明的工具

### Requirement: 技能按助手勾选

助手的技能名单 MUST 独立于工具勾选保存为技能名数组。运行时 MUST 只注册名单里的技能；名单为空 MUST 表示该助手没有技能。保存时出现未注册的技能名 MUST 被拒绝并返回可读错误，已有名单 MUST NOT 被改写。

#### Scenario: 勾选两个技能

- **WHEN** 助手技能名单同时含 `device-management` 与另一个合法技能
- **THEN** 运行时可用技能列表同时含这两个

#### Scenario: 空名单

- **WHEN** 助手没有勾选任何技能
- **THEN** 运行时可用技能列表为空
- **AND** 不注册技能查看器

#### Scenario: 未知技能被拒绝

- **WHEN** 保存助手时名单里有一个不存在的技能名
- **THEN** 保存失败并返回可读错误
- **AND** 已有技能名单保持不变

### Requirement: 管理员专属技能按会话发起人过滤

`admin/` 下的技能 MUST 只注册给发起人为管理员的会话。管理员判定 MUST 与平台既有口径一致：超级管理员，或持有助手作者授权。发起人不是管理员的会话 MUST NOT 看到管理员专属技能。同一助手在不同发起人的会话里可用技能列表 MUST 可以不同。

#### Scenario: 管理员会话可见

- **WHEN** 管理员发起会话，且助手技能名单含一个管理员专属技能
- **THEN** 该会话的可用技能列表含该技能

#### Scenario: 普通用户会话不可见

- **WHEN** 普通用户发起会话，且助手技能名单含一个管理员专属技能
- **THEN** 该会话的可用技能列表不含该技能
- **AND** 平台技能与通用技能照常可用

#### Scenario: 历史会话没有发起人

- **WHEN** 发起人缺失的历史会话带了管理员专属技能
- **THEN** 该会话按非管理员处理，不注册管理员专属技能
- **AND** 对话不因此中断

### Requirement: 技能失败隔离

单个技能目录非法（缺少 `SKILL.md`、frontmatter 缺字段、读取失败）时，系统 MUST 跳过该技能并记录可读告警，其余技能 MUST 照常可用。技能加载失败 MUST NOT 中断助手装配。

#### Scenario: 坏技能不影响好技能

- **WHEN** 技能目录里有一个 frontmatter 缺 `description` 的技能
- **THEN** 该技能被跳过
- **AND** 其余合法技能仍出现在可用技能列表中
- **AND** 助手装配成功

### Requirement: Govee Home 技能提供操作要点

系统 SHALL 在 `engines/backend_bridge/skills/platform/govee-home/SKILL.md` 提供 `govee-home` 平台技能，frontmatter MUST 含非空 `name: govee-home`、`description`，以及声明 `adb` 工具域「全部」预设的 `tools`。正文 MUST 至少覆盖以下经真机复核的操作要点：绿色相机快照浮层可用旁边箭头收起或展开，快照弹窗出现时应取消或返回关闭且不要在无弹窗时按返回退出详情页；详情页功能格同一时刻只有一个模式被选中并以蓝色填充，底部内容区随模式整体切换，看不到 DIY 列表时直接点 DIY 功能格切回而不是滑动寻找或重复点击；DIY 灯效保存后必须等待加载并确认详情页「我的DIY」列表出现新条目，未回到列表时不能交接；同一坐标连续点击无变化时应换入口或上报。

#### Scenario: 技能列出并声明工具

- **WHEN** 平台扫描技能根目录
- **THEN** 可用技能包含 `govee-home`
- **AND** 它属于 `platform` 类型并声明 `adb` 全部预设

#### Scenario: 正文覆盖快照浮层与模式面板

- **WHEN** 模型通过 `Skill` 查看器读取 `govee-home` 正文
- **THEN** 正文包含快照绿色浮层的收起/展开方式、模式选中蓝色填充与底部面板随模式切换的说明

#### Scenario: 正文覆盖 DIY 完成条件

- **WHEN** 模型读取 `govee-home` 正文
- **THEN** 正文写明保存后要等待加载并在「我的DIY」列表看到新条目才算完成
