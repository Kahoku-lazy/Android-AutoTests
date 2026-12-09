# frontend-tabs Specification

## Purpose

TBD - created by archiving change unify-tabs. Update Purpose after archive.

## Requirements

### Requirement: 页签唯一组件

页签 MUST 只使用 `FilterTabs`。模块 MUST NOT 新建页签组件或定义 `*-tabs` / `*-tab` 皮肤类。

#### Scenario: 知识库页签

- **WHEN** 渲染知识库右侧查询/评测页签
- **THEN** 使用 `FilterTabs variant="boxed"`，不再有 `.ks-tabs` / `.ks-tab`

#### Scenario: 串口日志页签

- **WHEN** 渲染无线端口/日志关键词页签
- **THEN** 使用 `FilterTabs variant="boxed"`，不再有 `.sl-tabs` / `.sl-tab`

### Requirement: 三种 variant

`FilterTabs` MUST 提供 `default`（胶囊筛选）、`solid`（控件条）、`boxed`（方角手绘）三个 variant；模块 MUST 通过 variant 选择外观，MUST NOT 覆盖 `filter-tab` 的描边、圆角、阴影、字号。

#### Scenario: 报告查看器

- **WHEN** 渲染报告/概览/阶段/事件流页签
- **THEN** 使用 `variant="solid"`，模块只保留下边距

### Requirement: 强调色参数化

`boxed` 的激活底色与焦点轮廓 MUST 由 `accent` 属性注入；模块 MUST 传颜色令牌而不是写死色值。

#### Scenario: 知识库强调色

- **WHEN** 知识库页签激活
- **THEN** 使用 `accent="var(--c-case)"`，不新增私有颜色
