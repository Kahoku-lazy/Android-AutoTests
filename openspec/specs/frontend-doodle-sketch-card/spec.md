# frontend-doodle-sketch-card Specification

## Purpose

定义前端共享撕纸入口卡（资源网格：项目）在 Hand-Drawn Doodle 主题下的可见行为、cycle 配色与无障碍要求，保证用例项目列表使用同一组件。

## Requirements

### Requirement: Shared sketch card uses torn-paper doodle shell

系统 MUST 通过共享 `SketchCard` 呈现可进入的资源网格项。默认外观 SHALL 采用撕纸卡壳：2.5px 虚线墨色描边、近直角、无模糊的色块硬偏移阴影、34px 墨线图标方块填充 accent；SHALL NOT 再使用顶部实色 accent 条 + 大圆角实线边作为这三处列表的默认卡片。

#### Scenario: Default sketch card renders doodle shell

- **WHEN** 页面渲染共享撕纸入口卡
- **THEN** 卡片可见虚线边框、近直角、硬偏移色阴影与色块图标
- **AND** 标题、描述（空则「暂无描述」）、右下角 meta 可见

### Requirement: Grid accent cycles module colors

同一网格内相邻卡片的 accent（图标底与硬阴影）MUST 按列表 index 循环 8 个模块色令牌 `--c-dashboard` / `--c-device` / `--c-element` / `--c-case` / `--c-runner` / `--c-report` / `--c-ai` / `--c-workflow`。SHALL NOT 把整页锁成单一模块色。

#### Scenario: Adjacent cards use different module accents

- **WHEN** 网格渲染不少于 2 张卡
- **THEN** index 0 与 index 1 的 accent 令牌不同
- **AND** index 8 与 index 0 使用同一令牌（模 8 循环）

### Requirement: Keyboard and reduced motion

可点击的撕纸入口卡 MUST 支持键盘 Enter / Space 激活进入。在 `prefers-reduced-motion: reduce` 下 MUST NOT 依赖倾斜或位移动效传达可交互性；静态虚线边与硬阴影仍保留。

#### Scenario: Keyboard activation

- **WHEN** 撕纸卡获得焦点且用户按下 Enter 或 Space
- **THEN** 系统执行与主键击相同的进入行为

#### Scenario: Reduced motion disables tilt

- **WHEN** 用户环境为 `prefers-reduced-motion: reduce`
- **THEN** 悬停 MUST NOT 播放旋转或位移动效
- **AND** 虚线边与硬阴影仍可见

### Requirement: Case project list consumes SketchCard

用例项目列表 MUST 使用共享 `SketchCard`。SHALL NOT 继续维护私有 `project-card__accent` 顶条实现。

#### Scenario: Case project list uses SketchCard

- **WHEN** 用户打开用例管理且存在至少一个项目
- **THEN** 每张卡为 `SketchCard` 撕纸壳
- **AND** 点击卡片进入该项目工作台
- **AND** 删除控件不冒泡为进入

### Requirement: 项目卡片标题与删除键

案例项目卡片 MUST 把标题放在图标同一行的右侧，MUST NOT 让标题另起一行。删除键 MUST 使用平台的通用删除图标（垃圾桶）并带红色填充，MUST NOT 用淡化的纯文字 `×`。删除键 MUST 仍然带可读的 `aria-label` 与提示文案，点击 MUST NOT 触发卡片进入。

#### Scenario: 卡片标题在图标右侧

- **WHEN** 用户打开用例管理的项目列表
- **THEN** 每张卡片的标题与图标在同一行，标题紧跟图标之后

#### Scenario: 删除键是红色删除图标

- **WHEN** 用户查看任一项目卡片
- **THEN** 右上角是带红色填充的垃圾桶图标，而不是淡化的 `×`
- **AND** 悬停有提示、点击弹出删除确认，不会进入项目

### Requirement: 项目卡片标题字重为 600

用例项目列表的卡片标题 MUST 使用字重 600（半粗），MUST NOT 继续使用 800（heavy）。标题字号、字族、位置与图标同行关系保持既有口径。

#### Scenario: 卡片标题半粗显示

- **WHEN** 用户打开用例管理的项目列表
- **THEN** 每张项目卡片标题的计算 `font-weight` 为 600

### Requirement: 项目卡片提供编辑项目入口

用例项目卡片 MUST 在卡片右上角提供编辑键，位置与删除键并列且不遮挡标题。编辑键 MUST 带可读的 `aria-label` 与提示文案，并使用编辑图标；点击编辑键 MUST NOT 触发卡片进入项目，而是打开项目编辑弹窗，弹窗内可编辑名称与描述。

#### Scenario: 点击编辑键不进入项目

- **WHEN** 用户点击项目卡片右上角的编辑键
- **THEN** 打开项目编辑弹窗
- **AND** 页面不跳转到项目用例表

#### Scenario: 编辑键可读可发现

- **WHEN** 用户悬停项目卡片编辑键
- **THEN** 出现可读的编辑提示
- **AND** 编辑键带 `aria-label`
