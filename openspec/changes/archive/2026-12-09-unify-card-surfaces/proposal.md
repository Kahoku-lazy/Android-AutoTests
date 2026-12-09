## Why

41 个带模块样式的 card 类里，真正决定布局的只有 4 种卡片和 2 个网格容器；4 套表面几何各自重复定义描边、圆角、阴影、内边距。需求方确认按推荐方案收敛：表面用类、assistant/sop 保留两种布局、网格用两个修饰类。

## What Changes

- `shared/styles/cards.css` 新增 `.surface` + `--dashed` / `--sketch` / `--flat`，4 种卡片共用一套表面几何。
- 新增 4 个布局修饰：`.card--center` / `.card--peer` / `.card--info` / `.card--step`，只写 flex 方向、间距、内边距。
- `assistant-card`、`sop-card`、`tape-card`、`rv-card` 移除表面几何，改用 `.surface` + 布局修饰。
- 新增 `.card-grid` + `--five` / `--auto`，替换 `ai-cards` / `ks-report__cards`。
- 23 个子元素与 9 个 KpiCard/AppCard 模块覆盖保持不动。

## Capabilities

### New Capabilities

- `frontend-card-surfaces`: 卡片表面、4 种布局修饰与网格容器的共享类契约。

### Modified Capabilities

无。

## Impact

- `shared/styles/cards.css`、`AssistantCard.vue`、`DashboardView.style.css`、`StepCard.vue`、`EvalReport.vue`。
- 不改业务、路由、接口与数据；子元素类名与 DOM 结构保持不变。
