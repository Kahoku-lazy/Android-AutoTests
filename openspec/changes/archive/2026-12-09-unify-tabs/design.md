## Context

`KsPanelTabs` 与 `SerialLogTabs` 的实现逐字重复，仅激活色与类名不同；报告查看器已用 `FilterTabs`。目标是把三处收成一个组件、三个 variant。

## Goals / Non-Goals

**Goals:**

- 删除两个私有页签组件与 6 个私有类。
- `FilterTabs` 支持 `boxed`，知识库/串口零 skin 覆盖。
- 保留知识库的 case 色、串口的 dashboard 色激活底。

**Non-Goals:**

- 不改页签数据、切换行为、键盘语义。
- 不改报告查看器的 solid 外观。

## Decisions

### 1. 扩展 FilterTabs，不新建 Tabs 组件

已有组件承担页签语义（`tabs`、`v-model`、count），只差一个手绘方角外观；新建组件会再造一个池。

### 2. boxed 用 accent 属性

激活底色与 focus 轮廓通过 `--tabs-accent` 注入，避免把 `var(--c-case)` / `var(--c-dashboard)` 写进共享 CSS，也避免模块覆盖 `filter-tab`。

### 3. 报查看器保留 rv-tabs 仅作布局

`.rv-tabs` 只保留下边距，不再改描边/字号；不属于皮肤。

## 模块防火墙自检

只改 shared 组件、知识库、串口日志与串口测试；不触碰其他模块。

## Risks / Trade-offs

- [boxed 外观与原实现有细微差异] → 以原 KsPanelTabs 的 2px 描边/2px 阴影为准，浏览器截图对照。
- [accent 用 CSS 自定义属性] → 值来自模块令牌，不引入新色值；门禁批 9 允许 var() 引用。

## Migration Plan

1. FilterTabs 增 boxed/accent 与单测。
2. 迁知识库、串口，删除两个组件。
3. 看板与截图验收。

## Open Questions

无。
