## Why

前端控件与样式已经形成三套并行的皮肤体系：令牌与 5 个控件组件集中在 `shared/`，但按键仍有 `control-key`、`DoodleBtn`、`el-button` 三套，标签有 20 个基础皮（71 个类名中 62 个模块私有），表格有 10 个基础皮（9 个模块私有）。全局体检同时发现 3 个 0 引用组件、2 个孤立 CSS 文件、66 个死类名、86 处同名类跨文件覆盖，维护成本与视觉漂移持续累积。

## What Changes

- **清死件**：删除 0 引用组件 `TaskCountBars`、`AppTabs`、`SplitHandle`；删除孤立 CSS `CaseStepDrawer.style.css`、`SheetTagPicker.style.css`；删除 31 个散落死类名（含 `.ops-identity*`、`.vis-chip`、`.wb-btn`、`.table-card`、`.th-ico`、`.mcfg-search` 等）。
- **标签收口**：把状态语义的 5 套实现（`ops-state`、`status-pill`、`report-status`、`eval-chip`、`session-status`）迁移到 `ControlChip`；行内标识（`case-chip`、`creator-tag`、`lk-badge` 等）保留，但统一到 2px 描边 / 2px 圆角 / 16px 字号的共享 token 组合。
- **表格收口**：新增 `shared/styles/table.css`，把 `bug-table`、`report-table`、`device-table-wrapper`、`bank-table` 的差异抽成 `AppTable` 的 `skin` 变体；删除重复的 `table-toolbar` 与 `ac-table` 双份定义。
- **按键收口**：删除无引用的 `wb-btn` 皮肤；写清 `control-key`（列表/工具条）与 `DoodleBtn`（表单/弹窗）的边界；私有 `*-btn` 只减不增。
- **看板扩容**：`/dev/controls` 从 5 个控件扩展到按键、表格、标签、输入、分页、分段、页签、卡片与 patterns 的完整目录。
- **令牌清理**：为 138 个未被 `var()` 引用的 token 出确认清单，删除确认无用的别名与遗留。
- **门禁**：新增「孤立 CSS 文件」「0 引用组件」「CSS 类 0 引用（带例外清单）」三项检查，阻止死代码回流。

## 关联文档

无关联 PRD。本轮直接由 2026-12-08 前端组件与样式全局体检结论驱动，属存量收口与视觉统一，不新增业务需求。

## Capabilities

### New Capabilities

- `frontend-controls-consolidation`: 控件皮肤单一来源、组件目录完整、未引用代码清理与门禁约束。

### Modified Capabilities

无。

## Impact

- 前端代码：`frontend/src/shared/components/**`、`frontend/src/shared/styles/**`、`frontend/src/modules/{bug-manager,device-pool,report-generator,ops-console,case-manager,ai-assistant,task-list}/**`、`frontend/src/views/DevControls.vue`。
- 工具链：`frontend/tests/check-style-gates.mjs` 或新增 `frontend/tests/check-unused-styles.mjs`，`frontend/package.json` 脚本。
- 测试：`frontend/tests/**`（控件与页面单测）、1440/1280 截图对照。
- 不涉及后端接口、数据库、任务调度与计费。
