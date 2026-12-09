## Context

`ControlChip` 目前只有 5 档 tone 与一种方角形态，被当作状态、类型、身份通用标签；20 个模块私有类进一步扩散。表格有 paper/flat/模块覆盖三套皮肤。需求方已确认 3+4 色终稿，见 `temps/control-visual-proposal.html`。

## Goals / Non-Goals

**Goals:**

- 标签 1 个组件、2 形态、3+4 槽位、0 私有类。
- 非标签拆 4 原子。
- 表格 1 皮肤，`AppTable` 默认 flat。
- 门禁阻止私有 chip/badge/tag/pill 回流。

**Non-Goals:**

- 不改按键（已两种 tone）。
- 不合并卡片、输入、分页、页签。
- 不改业务、路由、接口与数据。

## Decisions

### 1. 3+4 色复用现有色 token，不新增裸值

- 类型蓝：`--color-blue-53-s53-fill-ui`
- 类型/状态琥珀：`--color-orange-37-s87-fill-ui`
- 墨：`--ink`
- 状态绿：`--color-green-33-s46-fill-ui`
- 状态红：`--color-red-46-s52-fill-ui`

共用 5 个色值，7 个语义槽位。备选：新增 5 个芯片专用 token。否决原因：现有色已足够接近终稿，新增会扩大令牌面。

### 2. API：variant + tone，运行时约束

```ts
type ChipVariant = "type" | "status"
type ChipTone = "info" | "warning" | "neutral" | "running" | "success" | "danger"
props: { variant?: ChipVariant; tone?: ChipTone; dot?: boolean; label: string }
```

`type` 只用 `info / warning / neutral`；`status` 只用 `running / success / warning / danger / neutral`。`dot` 仅 status 生效。

### 3. 非标签原子

新增 `shared/components/atoms/`：

- `AttachmentChip`：附件名 + 删除按钮。
- `SectionTag`：`doc-tag` 的替代，浅色方角。
- `StatusDot`：10px 圆点 + aria-label（原 `session-status`）。

`lk-badge` 实际是 🔑 图标徽标，不是计数徽标；保留为身份图标，不新建 `CountBadge`。

### 4. 表格单皮肤

`table.css` 只保留 flat 规则；`AppTable` 的 `skin` prop 默认改 `flat`，删除 `paper` 分支与样式。模块只允许强调色与列宽。

### 5. 迁移台账

20 个私有类按终稿映射：

- 类型：`conn-chip`、`lk-scope-tag`、`rv-badge`、`lp-badge`、`sidebar-menu__badge`、`bug-id__badge`、`case-chip`、`timeline-item__tag`、`creator-tag`。
- 状态：`assistant-card__chip`、`sop-card__chip`、`report-status`、`ops-state`、`badge`/`badge-exec`/`badge-process`/`badge-locked`、`dev-id__badge`。
- 原子：`lk-badge`→`CountBadge`、`doc-tag`→`SectionTag`、`chat-composer__chip`→`AttachmentChip`、`session-status`→`StatusDot`。
- 按键：`act-pill`→`control-key--sm`。

### 6. 门禁

- `check-style-gates` 批 7 扩展：模块 CSS 出现 `-(chip|badge|tag|pill)` 选择器失败；`ControlChip` 组件组合必须在 manifest 登记。
- `controls.manifest.json` 的 `ControlChip` 增加 `variants` 与 `tones`。
- 看板只展示登记组合。

## 模块防火墙自检

只改 `frontend/`，不触碰后端 App、数据库、计费与依赖方向。

## Risks / Trade-offs

- [3 色类型丢失红绿] → 平台错误等归琥珀；状态才用红绿。
- [迁移遗漏私有类] → 迁移后跑 `check-unused-styles` 与全仓搜索，旧类必须为 0。
- [表格 paper 删除影响个别页] → 逐页 1440/1280 截图；行为类 CSS 保留。
- [原子抽离影响附件删除交互] → 单测覆盖删除事件与可访问名。

## Migration Plan

1. P0：ControlChip API/CSS/单测/看板；现有调用点显式补 variant。
2. P1：状态标签迁移。
3. P2：类型标签迁移 + `act-pill` 改按键。
4. P3：4 个原子抽离。
5. P4：表格 flat 单皮肤。
6. P5：删除旧类、门禁、文档、全量验收。

## Open Questions

无。
