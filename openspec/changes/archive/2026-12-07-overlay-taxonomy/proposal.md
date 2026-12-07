## Why

平台有 16 处 `ElMessageBox`、14 个 `el-dialog`、5 个 `el-drawer`。语义上早就能分出「删除 / 停用 / 输入 / 表单 / 详情」，但**视觉上它们是 35 个各自为政的弹窗**：14 个 dialog 用了 8 种宽度（420/440/460/480/520/560/760/960），7 个自己写 footer、7 个把按钮塞在正文里，两种按钮族（`el-button` 与 `DoodleBtn`）并存；5 个抽屉 3 种宽度，其中模型配置抽屉是编辑表单却没关「点遮罩关闭」，一点就丢改动。同时 15 处 confirm 全写 `type: "warning"`、无一处危险色，`ElMessageBox` 在 `style.css` 里没有任何皮肤。语义分了类，视觉和令牌没跟上，新弹层只会继续各写各的。

## What Changes

- **把弹层外观收敛为六个模板**，模块只填内容、不再决定外壳：

  | 模板 | 容器 | 宽度 | 底部 | 关闭策略 | 承载 |
  |---|---|---|---|---|---|
  | 认证卡 | 整页卡片 | 既有 | 单提交按钮 | — | 登录、注册 |
  | 窄表单弹窗 | `el-dialog` | 520 | 取消 + 提交 | 遮罩不关 | 助手、工作流、项目、知识库模块、评测触发、检索设置、网络连接、关键词、端口 |
  | 宽表单弹窗 | `el-dialog` | 960 | 取消 + 提交 | 遮罩不关 | 新建任务、评测题 |
  | 提示弹窗 | `el-dialog` | 440 | 知道了 | 遮罩可关 | 登录错误、活动历史 |
  | 确认弹窗 | `ElMessageBox` / `el-dialog` | 440 | 取消 + 动作词 | 遮罩不关 | 16 处决策 + 删除设备 |
  | 侧滑详情 | `el-drawer` | 520 / 760 | 可选操作区 | 只读可关、编辑不关 | 5 个抽屉 |

- 新增四个模板组件 `FormDialog` / `NoticeDialog` / `ConfirmDialog` / `DetailDrawer`，位于 `frontend/src/shared/components/patterns/`；模块 SHALL NOT 再直接写 `el-dialog` / `el-drawer` 标签。
- **宽度从 8 种收敛到 3 种**（440 / 520 / 960），抽屉从 3 种收敛到 2 种（520 / 760），全部登记为 `--comp-dialog-width-*` / `--comp-drawer-width-*` 令牌。
- 保留上一轮已定的「容器 × 语义」两轴分类与 `severity` 三档：分类解决命名，模板解决长相，两件事分开。
- 新增共享决策层 `confirm.ts`，`severity` 必填、`danger` 时 `confirmText` 必填；16 处 MessageBox 全部迁入。
- `style.css` 补 `.el-message-box` 纸面皮肤、`.el-button--danger` 与 `.el-message-box .el-button` 的纸面按钮皮肤；`tokens.css` 新增 `--comp-messagebox-*`、`--comp-btn-danger-*`、模板宽度令牌，值全部引用已登记原子，不新增色值。
- 危险实心按钮底色由 `--color-red-69`（白字 2.9:1）改为 `--color-red-46`（6.0:1），触发按钮与确认按钮同色。
- `ConfirmButton` 的 `type` prop 换成 `severity`，3 处调用点同步改（**BREAKING**，源码级）。
- 新增门禁 `npm run lint:overlay`，三条规则：`ElMessageBox` 只允许出现在 `confirm.ts`；`el-dialog` / `el-drawer` 标签只允许出现在四个模板组件里；`style.css` 必须保留 `.el-message-box` 皮肤。
- 不改业务文案（除 `ModulePanel` 默认确认文案「确定」→「删除」）、业务流程与后端接口。

## 关联文档

无关联 PRD。来源：前端覆盖层代码事实审计——按 `frontend/src` 逐处清点 35 个弹层调用点（16 MessageBox / 14 dialog / 5 drawer），模板映射见 design.md 的存量清点表。本单只做覆盖层的分类、模板、皮肤与门禁，不含业务功能变更。

## Capabilities

### New Capabilities

无。本单是既有 L5 覆盖层能力的行为收紧，不引入新能力。

### Modified Capabilities

- `frontend-l5-overlay`: 新增「覆盖层分类为容器与语义两轴」「决策浮层必须声明后果等级」「外观收敛为六个固定模板」「MessageBox 与 dialog/drawer 同源纸面皮肤」「弹层外壳与确认单一实现并由门禁守住」「弹层外观归平台、模块只留内容」「所有弹层经同一关闭契约收尾」「弹层生命周期在开发期可观测、在 CI 有基线」八条需求；修改「关闭策略随输入内容」使其覆盖 MessageBox 决策浮层与编辑态抽屉。

## Impact

| 面 | 影响 |
|---|---|
| 共享层 | 新增 `patterns/{confirm.ts,FormDialog.vue,NoticeDialog.vue,ConfirmDialog.vue,DetailDrawer.vue}`；改 `ConfirmButton.vue`、`DoodleBtn.vue`；改 `style.css` 与 `tokens.css` |
| 前端模块 | 16 个 MessageBox 迁移：`ai-assistant` 4、`case-manager` 4、`serial-log` 3、`ops-console` 3、`shared` 2；14 个 dialog 换成模板：窄表单 9、宽表单 2、提示 2、确认 1；5 个 drawer 换成 `DetailDrawer` |
| 视觉 | 7 个 dialog 宽度变化（440→520、480→520 ×2、760→960、560→440、460→440、420→440），2 个抽屉宽度变化（460→520）；确认按钮由柠黄变深红；提示按钮统一为「知道了」 |
| 门禁 | 新增 `frontend/tests/check-overlay-usage.mjs`、`package.json` 的 `lint:overlay`、`utils/check_gates.py` 的 `overlay-usage`、`.github/workflows/ci-phase1.yml` 的 gates 列表 |
| 测试 | 新增 `frontend/tests/shared/p0/confirm.spec.ts` 与四个模板的渲染用例；7 个 mock 了 `ElMessageBox` 的 spec 与 4 个 stub 了 `el-dialog` / `el-drawer` 的 spec 需同步改 |
| 文档 | `.agents/lint/frontend-style.md` 补模板选型表与门禁行；`openspec/specs/frontend-l5-overlay/spec.md` 归档时追加/替换对应需求 |
| 不涉及 | 后端、API、DB、业务流程、认证卡外观 |
