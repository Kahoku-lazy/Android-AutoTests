## Purpose

定义平台视口纸面底色与主内容区稀疏涂鸦装饰层的可见行为，使全站背景对齐 hand-drawn doodle 原型，同时保持侧栏干净与内容可交互。

## Requirements

### Requirement: Main content has non-interactive doodle layer
系统 SHALL 在主内容区背后呈现稀疏手绘风 SVG 涂鸦装饰（如星点、咖啡渍环、波浪线等）。该装饰层 MUST 不拦截指针事件，且 MUST NOT 绘制在侧栏区域内。

#### Scenario: Doodles visible behind content
- **WHEN** 用户进入带侧栏的工作台页面
- **THEN** 主内容区背景可见稀疏涂鸦，侧栏背景无同类涂鸦

#### Scenario: Doodles do not block interaction
- **WHEN** 用户点击主内容区按钮、表格行或表单控件
- **THEN** 交互正常命中目标控件，涂鸦层不挡住点击

### Requirement: No double paper texture in workbench pages
固定视口工作台页面（内容区滚动容器）MUST NOT 再叠加第二套点阵纸纹；与 L0 纸面策略保持一致。

#### Scenario: Workbench body has no dot grid
- **WHEN** 用户打开使用固定视口 + 内层滚动的工作台页面
- **THEN** 内容滚动容器背景不为点阵纸纹，且不与 L0 形成双层点阵

### Requirement: Scroll strategy unchanged
本变更 MUST NOT 改变 L0「视口固定 + 内层滚动」策略：`html`/`body` 仍保持高度链与溢出裁切口径；滚动仍发生在既有滚动容器内。

#### Scenario: Inner scroll still works
- **WHEN** 页面内容超出一屏
- **THEN** 用户仍可在既有主内容/内层滚动容器中滚动，且不会因本变更出现整页双滚动条

### Requirement: L0 canvas is solid blue-green tinted

文档根（`html` / `body` / `#app` 所在视口画布）在工作台页面 SHALL 使用纯平的蓝绿混合浅色 `#f3fbfa`（蓝 11% + 绿 11% + 白 78%）；MUST NOT 使用点阵、横线本、网格纹理，MUST NOT 再保留右下角绿色径向渐变。登录页 MUST 保持现有暖白横线本，不随本需求变化。

#### Scenario: 工作台视口显示蓝绿画布

- **WHEN** 用户打开带侧栏的工作台页面（知识库 / 串口 / 用例 / 报告查看）
- **THEN** 主内容画布为 `#f3fbfa` 纯平色，无暖黄色、无绿色径向、无点阵纹理

#### Scenario: 登录页保留暖白横线本

- **WHEN** 未登录用户打开 `/login`
- **THEN** 页面仍为暖白纸面与横线本纹理，画布与字号不发生视觉变化

#### Scenario: 内层滚动容器不叠第二层纸纹

- **WHEN** 页面内容超出视口
- **THEN** 内层滚动容器背景透明，不叠加第二层点阵或纸纹，滚动仍发生在既有容器内
