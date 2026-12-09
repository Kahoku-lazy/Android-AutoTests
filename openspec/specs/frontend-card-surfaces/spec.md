# frontend-card-surfaces Specification

## Purpose

TBD - created by archiving change unify-card-surfaces. Update Purpose after archive.

## Requirements

### Requirement: 卡片表面共享

卡片 MUST 共用 `.surface` 基础类提供描边、圆角、背景、阴影；差异 MUST 只用 `--dashed` / `--sketch` / `--flat` 三个修饰表达。模块 MUST NOT 再私有定义这四项几何。

#### Scenario: 助手名片

- **WHEN** 渲染助手名片
- **THEN** 使用 `.surface.card--center`，模块样式只保留 marker 变量与过渡

### Requirement: 四种布局修饰

卡片布局 MUST 只使用 `.card--center` / `.card--peer` / `.card--info` / `.card--step` 四个修饰；模块 MUST NOT 再定义 flex 方向、对齐与卡片内边距。

#### Scenario: 折叠步骤卡

- **WHEN** 渲染报告步骤卡
- **THEN** 使用 `.surface--sketch.card--step`，头部与 body 子元素不变

### Requirement: 网格容器共享

多卡网格 MUST 使用 `.card-grid`，列策略 MUST 只用 `--five`（固定 5 列）或 `--auto`（auto-fit 最小 140px）。模块 MUST NOT 再定义 `grid-template-columns` 与网格间距。

#### Scenario: 报告指标网格

- **WHEN** 渲染评测报告指标卡
- **THEN** 使用 `.card-grid.card-grid--auto`，子卡内容不变
