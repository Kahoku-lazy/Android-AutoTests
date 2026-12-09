## Why

平台仍有 4 个高占比页面（知识库、串口日志、用例管理、测试报告查看）沿用纸黄底与 20px 正文：报告查看页实测 48.3% 可见纸黄，串口 36.2%、用例 27.8%；AI 评测、BUG 详情抽屉等子页也有局部纸底。字体同时存在刻度倒挂——`--font-size-sm` 解析为 20px，正文比卡片标题（16px）还大，表头带 1.44px 中文不适用字距。控件收敛（`unify-button-tones` / `unify-tabs` / `unify-tags-tables` / `unify-card-surfaces`）已完成，现在需要把视觉主题、字号刻度与页面/子页覆盖一次收口。

## What Changes

- **BREAKING** L0 画布从暖白纸面改为蓝绿混合的 `#f3fbfa`（蓝 11% + 绿 11% + 白 78%）；卡片纯白、浅底 `#eefaf7`、描边 blue-82、主行动 blue-53；Element Plus 主题同步改蓝。登录页保留现状，登记为例外。
- **BREAKING** 字号刻度归一：`--font-size-sm` 20→16，正文 16/400、行高 1.55；表头 18/600 去字距与 uppercase；卡片标题 20、设备/评测行 16、meta 14；侧栏导航 16。20px 只保留给卡片标题 / KPI 标签，24 页标题，32 KPI 数字。
- 覆盖 15 条生产路由与 22 个子页/浮层：4 个高占比页面、报告查看 5 页签、AI 评测条与 3 张口径卡、BUG 详情抽屉；10 个 `FormDialog`、5 个 `DetailDrawer`、2 个提示框、知识库/串口页签统一。
- 子页壳一次修：dialog/drawer body 14→16、label 14→16、input 14/20→16，去掉压过弹层皮肤的 `!important`。
- 新增 `frontend/tests/surfaces.manifest.json` 与自动断言：遍历全部路由与子页，禁止纸底、越界字号、表头字距。
- 不重做已完成的按键、页签、标签、表格皮肤收敛，只消费 `unify-*` 的产物；不改布局、路由、接口与业务逻辑。

## 关联文档

无关联 PRD。本轮由 2026-12-08 需求方评审驱动，属视觉主题与字体规范收口；设计依据见 `temps/paper-to-blue-plan.html`，蓝白基准见 `temps/overlay-bluewhite-proto.html`。

## Capabilities

### New Capabilities

- `frontend-blue-white-theme`: 蓝绿画布、白卡蓝线、蓝主色、6 档字号刻度、15 路由 + 22 子页的覆盖约束与 surface manifest 门禁。

### Modified Capabilities

- `frontend-l0-paper-doodle`: L0 纸面从暖白改为蓝绿画布（登录页保留暖白为例外），其余涂鸦层与滚动策略不变。

## Impact

- 前端代码：`shared/styles/tokens.css`、`style.css`、`table.css`、`controls.css`、`sketched-kit.css`、`App.vue`、`tokens/sidebar.css`；`report-generator/viewer/**`、`ai-assistant/evals.style.css`、`bug-manager/components/BugDetailDrawer.style.css`、知识库/串口/用例/AI 卡片与弹窗样式。
- 工具链：`frontend/tests/surfaces.manifest.json`、surface 断言脚本、`package.json` 脚本；复用 `lint:styles` / `typecheck` / `lint:overlay`。
- 测试：15 条路由 + 22 个子页的 1440/1280 截图与像素/字号断言；登录页零 diff。
- 不涉及后端、接口、数据库、任务调度与计费。
