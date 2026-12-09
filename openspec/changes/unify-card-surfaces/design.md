## Context

4 种卡片表面各自写描边/圆角/阴影/内边距，2 个网格各自写列定义。需求方已确认推荐方案：表面用类、assistant/sop 保留两种布局、网格两个修饰类。

## Goals / Non-Goals

**Goals:**

- 4 套表面几何 → 1 套 `.surface` + 3 修饰。
- 4 个布局修饰集中到 cards.css。
- 2 个网格 → 1 个 `.card-grid` + 2 修饰。
- 23 个子元素、9 个共享覆盖不动。

**Non-Goals:**

- 不合并 assistant / sop 两种布局。
- 不把卡片做成一个组件。
- 不改业务与 DOM 结构。

## Decisions

### 1. 表面用类，不做组件

四种卡的结构差异大（居中名片 / 左对齐名片 / 信息卡 / 折叠卡），做成组件会产生 4 个 props 分支。纯视觉走共享类，符合控件池“按键/表格用类”的既有做法。

### 2. 表面几何统一为 ink 描边 + 偏移阴影

- `.surface`：`--size-stroke-base` 描边、`--app-radius-sm` 圆角、`--px-4` 偏移阴影。
- `--dashed` 只改 `border-style`；`--sketch` 改 `border-width` 与 `--px-3` 阴影；`--flat` 去阴影。
- 备选：保留 assistant 的 marker 色阴影。否决原因：会让表面重新分叉；marker 色只保留在头像/图钉。

### 3. 布局修饰只写方向与间距

`.card--center` / `--peer` / `--info` / `--step` 负责 flex 方向、对齐、gap、padding、position；模块类只留 marker 变量、transitions、子元素样式。

### 4. 网格两个修饰

`.card-grid--five` 固定 5 列；`--auto` 用 `minmax(var(--px-140), 1fr)`。不引入内联 CSS 变量。

## 模块防火墙自检

只改 `frontend/shared/styles` 与 3 个模块的组件/样式，不触碰其他模块边界。

## Risks / Trade-offs

- [assistant 卡片失去 marker 色描边/阴影] → 已确认接受；marker 仍用于头像、图钉。
- [表面统一后四卡看起来太像] → 布局修饰与子元素保留差异；`--dashed` / `--sketch` 保留辨识度。
- [网格断点行为变化] → `--five` 保持 5 列，窄屏沿用现有媒体查询；`--auto` 与原 auto-fit 一致。

## Migration Plan

1. P0：cards.css 增表面与布局修饰；迁 assistant / sop / tape / rv。
2. P1：迁两个网格容器。
3. P2：门禁、看板、截图。

## Open Questions

无。
