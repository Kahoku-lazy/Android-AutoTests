## Why

平台 9 个卡片场景各自重复写卡面（背景、描边、圆角、硬影、内距、微倾），同一个视觉参数散落在多个组件与模块 CSS 里。先在仪表盘验证一层通用卡面基座，可以降低后续迁移风险。

## What Changes

- 新增 `--comp-card-*` 卡面令牌（背景、描边、圆角、硬影、强调色）。
- 新增 `frontend/src/shared/styles/cards.css`：`.d-card` 基座与 `.d-card--accent` 变体。
- `KpiCard` 改为消费基座类（`d-card d-card--accent`），保留原有 `kpi-card` 类与 API。
- 仪表盘的 `StatsCard` / 概览卡作为试点验证页；视觉与行为不变。
- 不动 `AppCard` 的 `el-card` 与 `.part-card`（Element Plus `!important` 覆盖问题另开一步）。

## Capabilities

纯样式重构，无行为变化，`skip_specs: true`。

## Impact

- `frontend/src/shared/styles/tokens.css`
- `frontend/src/shared/styles/cards.css`（新增）
- `frontend/src/main.ts`
- `frontend/src/shared/components/KpiCard.vue`
- `frontend/tests/shared/p0/KpiCard.spec.ts`
- 使用 `KpiCard` 的页面：仪表盘、任务清单、BUG 单、报告、知识库（仅样式来源变化，DOM 类名与视觉保持）
