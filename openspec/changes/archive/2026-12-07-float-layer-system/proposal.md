## Why

平台浮层分两根轴：`overlay-taxonomy` 管阻塞层（modal / drawer），本单管**非阻塞层**（tooltip / popover / dropdown / select 下拉 / toast）。这一段目前是唯一没被收口的部分，三处各写各的：tooltip 有两套实现——2 处 `el-tooltip`，另有 **53 处原生 `title`** 散在 22 个文件；popover 全站唯一一例把皮肤写进了模块（`SheetColumnMenu.vue` 的 `:global(.el-popover.case-col-pop)`）；dropdown 与 22 个 `el-select` 的下拉沿用 Element Plus 出厂白框与默认蓝悬停，和弹窗不是同一套纸面语言。

## What Changes

- **定义非阻塞浮层的层级契约**：无遮罩、不锁焦点与页面滚动、点外部或移开即关闭；MUST NOT 承载决策与表单（那是 modal 的活）。
- **一套 popper 皮肤**：以 `.el-popper` 为基类，`is-light` 与 `is-dark` 都改纸面（纸底 + 墨色 1px 描边 + 不对称圆角 + 硬偏移影），新增 `--comp-popper-*` 令牌，统管 tooltip / popover / dropdown / select 下拉四类；模块 SHALL NOT 私写 `.el-popper` 皮肤。
- **tooltip 收敛为一套**：新增共享 `AppTooltip`（基于 `el-tooltip`，纸面皮肤），53 处原生 `title` 迁入（`iframe` 的 a11y `title` 保留）；模块 MUST NOT 直接写 `<el-tooltip>`，也不再靠原生 `title` 承载提示。
- **popover 皮肤回全局**：`SheetColumnMenu` 只保留宽度与定位，`:global(.el-popover.case-col-pop)` 删除。
- **菜单项状态色收口**：dropdown 菜单与 select 下拉的 hover / 选中 / 禁用取平台令牌（hover 柠黄、选中粗体、禁用灰），不回落到 EP 默认蓝。
- 新增门禁 `npm run lint:float`，三条规则：原生 `title`（白名单 `iframe`）命中 0、`:global(.el-popper` 命中 0、`<el-tooltip` 只允许出现在 `AppTooltip`。
- 不改 toast：`ElMessage` 已是纸面皮肤（`.el-message`），本单只在层级契约里给它定性。
- **BREAKING**：无。纯实现与视觉收口，不改任何交互流程与接口。

## 关联文档

无关联 PRD。来源：前端浮层代码事实审计——`frontend/src` 内 53 处原生 `title` 分布 22 个文件、2 处 `el-tooltip`、1 处 `el-popover`、1 处 `el-dropdown`、22 个 `el-select`（13 个文件）。与 `overlay-taxonomy`（阻塞层）同属浮层体系，两条轴互不依赖、可分别落地。

## Capabilities

### New Capabilities

- `frontend-l5-float-layer`: 非阻塞浮层（tooltip / popover / dropdown / select 下拉 / toast）的层级契约、popper 皮肤单点、tooltip 单点、菜单项状态色与门禁。

### Modified Capabilities

无。`frontend-l5-overlay` 明文把非模态浮层排除在 modal 口径之外，本单不修改它。

## Impact

| 面 | 影响 |
|---|---|
| 共享层 | 新增 `shared/components/AppTooltip.vue`；改 `style.css`（`.el-popper` 基类与四类浮层）、`tokens.css`（`--comp-popper-*`） |
| 前端模块 | 22 个文件 53 处 `title` 迁到 `AppTooltip`：`ai-assistant` 14 处、`ops-console` 7 处、`device-pool` 5 处、`case-manager` 4 处、`AppSidebar` 7 处、其余 5 处；`SheetColumnMenu` 去私有皮肤 |
| 视觉 | 22 个 select 下拉、1 个 dropdown 菜单、1 个 popover、全部 tooltip 的外观统一为纸面；select 下拉从 EP 白框变纸面是最大的一处变化 |
| 门禁 | 新增 `frontend/tests/check-float-usage.mjs`、`package.json` 的 `lint:float`、`utils/check_gates.py` 的 `float-usage`、CI gates 列表 |
| 测试 | 新增 `frontend/tests/shared/p0/AppTooltip.spec.ts`；受影响模块的 P0 用例回归 |
| 不涉及 | 后端、API、DB、toast 外观、阻塞层（另见 `overlay-taxonomy`） |
