## Purpose

让侧栏「数据」组三页（设备管理 / 串口日志 / 知识库）共用一套工作台骨架与控件口径，使「接入设备 → 采端口日志 → 查知识」成为同一条可预期的工作流，而不是三套互不相干的界面。

## ADDED Requirements

### Requirement: 三页共用四段式骨架

数据组三页 SHALL 由「页头 → 一条工具带 → 一个工作区 → 一条底栏」四段构成。页头 MUST 同时呈现标题与一句副标题；工具带 MUST 只有一条，承载该页的范围筛选、搜索与结果计数；分页控件 MUST 只出现在底栏；页面 MUST NOT 出现第二组翻页按钮或第二条工具带。

#### Scenario: 每页只有一条工具带

- **WHEN** 依次打开 `/devices`、`/serial-log`、`/knowledge-search`
- **THEN** 每页恰有一条工具带
- **AND** 每页页头都含标题与副标题

#### Scenario: 分页只在底栏

- **WHEN** 查看设备列表与端口列表的底栏
- **THEN** 底栏出现「第 X / Y 页 · 共 N」与上一页 / 下一页
- **AND** 工具带内没有翻页按钮

### Requirement: 模块色仅作强调色

三页的模块色 SHALL 只用于活动分区 chip、选中行、表纸描边与页头图标；MUST NOT 作为面板或整页底色。`/serial-log` MUST 以 `--c-workflow` 作为模块色，MUST NOT 以 `--c-device` 或 `--app-status-purple` 作为该页 accent 或页头图标主色。

#### Scenario: 串口页 accent 为青

- **WHEN** 打开 `/serial-log`
- **THEN** 活动分区 chip 与端口列表选中态取 `--c-workflow`
- **AND** 页头图标渐变主色为 `--c-workflow`

#### Scenario: 模块色不铺面

- **WHEN** 检查三页的工作区与面板底色
- **THEN** 面板、表格与工作区不使用模块色作为整块底色

### Requirement: 串口与知识库采用页内主从

`/serial-log` 与 `/knowledge-search` SHALL 使用页内主从布局：左侧常驻列（端口列表 / 检索域）MUST 始终可见，右侧工作区随选中项切换；核心读取操作 MUST NOT 由模态框或抽屉承载；进入右侧内容 MUST NOT 新增路由层级，也 MUST NOT 依赖面包屑或返回按钮找回上一层。

#### Scenario: 串口点端口切换日志区

- **WHEN** 在 `/serial-log` 点击任一端口
- **THEN** 右侧日志区切换为该端口的日志
- **AND** 左侧端口列表仍然可见
- **AND** 路由不变

#### Scenario: 知识库切换分区保留检索域

- **WHEN** 在 `/knowledge-search` 切换「提问」与「自动评测」
- **THEN** 左侧检索域仍然可见
- **AND** 路由不变

### Requirement: 默认视图不出现管理动作

三页默认视图 SHALL 只呈现读取与主操作。知识库的模块新增 / 编辑 / 停用 / 预建索引 / 删除 MUST 仅在「管理」态出现；设备管理的开发调试开关 MUST NOT 位于工具带或主操作行，且 MUST 仅在非生产构建可见。

#### Scenario: 知识库默认只读

- **WHEN** 超级管理员打开 `/knowledge-search`
- **THEN** 模块行不出现编辑 / 停用 / 预建索引 / 删除
- **AND** 点「管理」后这些入口才出现

#### Scenario: 设备开发调试不在生产视图

- **WHEN** 生产构建打开 `/devices`
- **THEN** 不出现开发调试开关
- **AND** 工具带与主操作行都没有该入口

### Requirement: 分区 chip 同款同几何

串口日志与知识库的分区切换 SHALL 由同一套手稿 chip 呈现：白底、2px 墨边、2px 位移硬阴影；选中态 MUST 按该页模块色着色（串口 `--c-workflow`、知识库 `--c-case`）；MUST NOT 使用 Element Plus 默认下划线 tabs。共享件 `AppTabs` 对其它模块的默认外观 MUST NOT 因本变更改变。

#### Scenario: 两页 chip 几何一致

- **WHEN** 对比 `/serial-log` 与 `/knowledge-search` 的分区 chip
- **THEN** 边框宽度、阴影位移与内边距一致
- **AND** 选中态底色分别为 `--c-workflow` 与 `--c-case`

#### Scenario: 不出现下划线 tabs

- **WHEN** 打开任一使用分区 chip 的页面
- **THEN** 分区条不出现 Element Plus 默认下划线样式
- **AND** 其它模块的 `AppTabs` 外观不变
