## Context

`KpiCard` 是纯 `div`，不依赖 Element Plus，是最安全的卡面基座试点。仪表盘的 `StatsCard` 与概览卡都走 `KpiCard`，可直接验证。`AppCard` 的 `el-card` 仍被 `style.css` / `workbench-theme.css` 的 `!important` 覆盖，本次不纳入。

## Goals / Non-Goals

**Goals**

- 建立可复用的 `.d-card` 卡面基座与 `--comp-card-*` 令牌。
- 让 `KpiCard` 消费基座，同时保持 DOM 类名、props、视觉与交互不变。
- 用仪表盘与 `KpiCard` 单测验证。

**Non-Goals**

- 不迁移 `AppCard` / `.part-card` / 助手卡 / 登录卡。
- 不新增 `CardSurface.vue`（等基座稳定后再评估）。
- 不改任何页面的业务逻辑与数据。

## Decisions

1. **基座放全局 CSS，而不是只放组件 scoped**
   - 原因：卡片跨模块复用，scoped 样式对插槽内容与 `el-card` body 不友好。
   - 取舍：全局类需要命名约束；用 `.d-card` 前缀隔离。
2. **KpiCard 先消费基座，AppCard 后置**
   - 原因：`el-card` 的 `!important` 会在基座类上产生优先级冲突；先验证纯 `div` 路径。
3. **令牌只加组合层，不复制原子值**
   - `--comp-card-*` 指向既有 `--app-*` / 颜色原子，不新增色值。

## Risks / Trade-offs

- [全局类冲突] → 只用 `.d-card` 前缀，不写元素选择器。
- [KpiCard 视觉回归] → 基座值与现有值逐项对齐，跑 `KpiCard` / `StatsCard` / dashboard 用例。
- [变量优先级] → 组件内仍用 `--card-*` 覆盖基座默认值，避免 `!important`。
- [后续 AppCard 迁移] → 先保持原样，等 Element Plus 全局皮肤清理后再做。

## Migration Plan

1. 落令牌与基座。
2. `KpiCard` 接入并跑单测。
3. 仪表盘冒烟；无视觉差异后，再评估 `AppCard` / `SketchCard`。
4. 回退：删除 `cards.css`、还原 `KpiCard` 的原生卡面声明即可。

## Open Questions

- 无。
