## Context

BUG 单存在 `BugTicket` 表，由失败任务自动登记（`bug_manager/api.py::record_task_bugs`），历史任务可经 `POST /api/bugs/sync/` 补录。`_visible_bugs(user_id)` 只校验登录身份、不过滤归属，因此台账本身是全库可见；台账页 [index.vue](frontend/src/modules/bug-manager/index.vue) 的筛选行已有「同步历史错误」按钮，表格已带勾选列与批量状态动作。

任务清单与测试报告的「调试 · 清空」都是 `ConfirmButton` + 危险确认 + 成功后重载，本次沿用同一套。

## Goals / Non-Goals

**Goals:**

- 一键清空 BUG 单，列表 / 概览 / 分布 / 归属同时归零。
- 与另两页的清空同款交互与文案风格。
- 清空可逆（靠「同步历史错误」补录），确认文案写明。

**Non-Goals:**

- 不做勾选批量删除（BUG 台账已有勾选，但只用于批量改状态）。
- 不动自动登记规则、同步幂等逻辑与 `BugTicket` 表结构。
- 不加权限门槛（与另两页清空一致，全库生效）。

## Decisions

### D1 清空 = 删除全部 `BugTicket` 行

- 备选：只删测试数据（按创建时间/关键字过滤）→ 需要额外的判定规则，用户没有要求。
- 选择 `BugTicket.objects.all().delete()`，与 `_visible_bugs` 的全库口径一致；返回 `deleted` 条数。任务与报告不动。

### D2 接口与落点

`bug_manager/api.py::clear_bugs()` 走 ORM，`views.py::BugClearAPIView` 只做分发，`urls.py` 把 `clear/` 排在 `<int:bug_id>/` 之前（避免被数字路由吞掉）。`operation_id="bug_ticket_clear"`，信封由既有渲染层统一加 `{status, data}`。

### D3 前端复用既有 composable 与确认单点

`useBugList` 增 `clearAll()`：调用 `clearBugs()` → 成功提示 `已清空 N 张 BUG 单` → `load()` → 页码回夹。页面用 `ConfirmButton`（与任务清单 / 报告台账同一单点实现），`disabled = !total`；成功后调 `clearSelection()` 清掉勾选。

### D4 文案

标题「调试 · 清空 BUG」，正文「将删除全部 BUG 单，且不可恢复；可用「同步历史错误」重新补录。确认清空？」。文案放 `constants.ts` 的 `BUG_CLEAR`，与 `BUG_SYNC` 并列，避免模板里写长中文。

## 模块边界约束

- 只在 `bug_manager` 内读写 `BugTicket`，不跨 App 调用；不新增自定义异常类（沿用 `ValidationError` / `Response`）。
- 前端保持模块内聚：`api.ts` 加一个函数，`useBugList` 加一个动作，页面只加按钮与事件。
- 不改 `.linting` 依赖契约、不改 `AGENTS.md`。

## Risks / Trade-offs

- [清空是全库、无门槛、无回收站] → 与任务清单、测试报告现状一致；确认文案写明不可恢复，并提示可同步补录。
- [清空后一次同步就把数据全补回来] → 属预期（清空不等于删除任务）；文案已说明，避免用户误判为永久删除。
- [误删真实 BUG 数据] → 二次确认 + 危险色按钮；真机验收用「先备份列表条数、清空、再同步补录」的方式演示，不留在空表状态。
- [页码越界] → 清空后 `load()` 前把当前页夹到有效范围，与报告台账同一处理。

## Migration Plan

新增端点无数据迁移；`openspec/openapi.yaml` 重生成后随单提交。回滚：移除路由、视图与前端按钮即可，被清掉的历史 BUG 单可用「同步历史错误」重建（处理状态会回到 `open`）。
