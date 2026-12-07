## 1. 后端

- [x] 1.1 `api.py`：`_report_locators(task_ids)` 批量取报告定位；`serialize_bug` 列表分支也输出 `report_run` / `report_name`。
- [x] 1.2 `api.py`：`batch_update_bug_status(user_id, ids, status)`，事务内 `update`，`resolved` 时写 `resolved_at`，其余置空。
- [x] 1.3 `serializers.py`：`BugBatchStatusInputSerializer`（ids 非空、status 枚举）。
- [x] 1.4 `views.py` + `urls.py`：`POST /api/bugs/batch-status/`。
- [x] 1.5 `tests/bug_ticket/api/test_bug_tickets.py`：批量改状态 + ORM 读回；空选择 400；列表返回报告定位。

## 2. 前端

- [x] 2.1 `AppTable`：`buildColumns` 透传 `type`（selection 列），且 type 列不再注入 default 渲染函数（否则选择列单元格为空）。
- [x] 2.2 `api.ts`：`batchUpdateBugStatus(ids, status)`。
- [x] 2.3 `helpers/openBugReport.ts`：统一打开报告，返回 `opened | missing | running | error`。
- [x] 2.4 `BugDetailDrawer` 改为调用该 helper，行为不变。
- [x] 2.5 `index.vue`：勾选列 + 批量操作条（标记已解决 / 已忽略 / 重新打开 / 取消选择），批量后刷新并清空选择。
- [x] 2.6 `index.vue`：关联任务改为按钮链接，按 `task_status` 着色，点击打开报告并按结果提示。
- [x] 2.7 `index.style.css`：三色链接样式（绿/红/灰），保留可点可键盘操作。

## 3. 验证

- [x] 3.1 `pytest tests/bug_ticket`（11 通过）、`ruff check` / `ruff format --check` 通过。
- [x] 3.2 `npm run typecheck`、`npm run lint:styles`、`npx vitest run tests/bug-manager`（24 通过）。
- [x] 3.3 浏览器实测：全选当前页 10 条；批量请求体 `{ids:[101,100],status:"resolved"}`、提示「已更新 2 条」；关联任务三色；无报告提示「报告不存在」。

## 验证结果

| 项 | 结果 |
| --- | --- |
| 后端 | 11 用例通过；批量更新落库断言 `resolved_at` 非空 |
| 前端 | typecheck / lint:styles / prettier / 24 单测通过 |
| 全选 | 表头勾选框选中当页 10 行，且不会打开详情抽屉 |
| 批量 | 拦截请求验证 payload 与成功后文案、选择清空 |
| 关联任务 | `failed` 红 `rgb(178,56,56)`、其它灰；点击任务无报告时提示「报告不存在」 |
