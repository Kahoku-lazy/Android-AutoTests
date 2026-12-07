## 决策

**D1：批量改状态走新端点，不让前端循环 PATCH。**
一次事务、一次鉴权、一个审计点；20 条也只是一条 SQL。备选「前端 `Promise.all` 调 20 次」否决：部分成功时状态不一致，且日志刷屏。

**D2：批量端点只改状态，不扩散到其它字段。**
需求只要求批量处理状态；批量改分类/删除都超出范围，避免误伤审计记录。

**D3：列表接口补报告定位，用批量查询避开 N+1。**
`serialize_bug` 此前只在 `detail=True` 时查 `Task.result` 拿 `report_run`/`report_name`。列表 500 行逐条查会 500 次查询，改为 `list_bugs` 先取本页 `task_id` 一次查回，序列化时按 id 取。

**D4：关联任务颜色按任务终态推导，不加字段。**
`completed` → 绿（PASS）、`failed` → 红（FAIL）、`interrupted`/`cancelled`/`running`/`pending` → 灰。报告本身没有 PASS/FAIL 字段，需求方已确认按任务终态推导。

**D5：点关联任务 = 打开报告，打开逻辑抽成共享 helper。**
文档报告仍走 `reportRoute`；旧式 HTML 报告走 `fetchTaskReport` + Blob 新窗口。抽屉与新列表链接共用同一函数，避免两处规则漂移。

**D6：全选只覆盖当前页。**
需求方确认。表头勾选框是 Element Plus 的 selection 列，天然作用于当前 `data-source`（即当前页 10 条），不引入「跨页选中」的隐藏状态。

## 接口

`POST /api/bugs/batch-status/`

```json
{ "ids": [1, 2, 3], "status": "resolved" }
```

响应 `{ "updated": 3, "status": "resolved" }`；`ids` 为空或状态非法返回 400。

## 风险与回退

| 风险 | 处置 |
| --- | --- |
| 批量误伤 | 只接受 `id__in` 且限定在 `_visible_bugs` 范围；前端二次确认可后续加 |
| 列表 N+1 | D3 的批量定位；单页最多 500 行但接口分页 10 行，实际一次查询 |
| 无报告时点击无反馈 | D5 统一返回 `opened` / `missing` / `running` / `error`，由页面弹不同提示 |
| 旧式 HTML 报告弹窗被拦截 | 沿用抽屉现有 Blob + `window.open`，行为不变 |

## 验证

- 后端：`pytest tests/bug_ticket` 全过，新增批量更新的落库断言与列表报告定位断言。
- 前端：`typecheck`、`lint:styles`、`vitest tests/bug-manager`。
- 页面：勾选 2 行批量改状态后刷新仍生效；关联任务三色；点击有/无报告、进行中三种提示。
