## Why

BUG 单列表现在只能一行一行改状态：`bug-manager` 只有单条 `PATCH /api/bugs/<id>/`，运营清理一批同类 BUG 要点十几次。同时「关联任务」列只是一个纯文本编号，看不到报告、也点不进去，只能先打开详情抽屉再点「查看报告」。

## What Changes

- 列表新增勾选列（支持当前页全选）与批量操作条：标记已解决 / 标记已忽略 / 重新打开。
- 新增 `POST /api/bugs/batch-status/`，一次事务内批量改状态；返回受影响行数。
- 「关联任务」由纯文本改为**按任务终态着色的可点链接**：completed 绿、failed 红、其余灰。
- 点击关联任务直接打开对应报告（文档报告走 `/reports?run=&name=`，旧式 HTML 报告新窗口打开）。
- 列表接口补发报告定位字段 `report_run` / `report_name`（此前只在详情返回），用一次批量查询避免 N+1。
- 无报告时的提示按任务终态区分：任务进行中提示「任务进行中，报告未生成」，其它提示「报告不存在」。

## 关联文档

无 PRD 需求编号：本变更为运营效率与列表可用性改进，`.openspec.yaml` 置 `skip_specs: true`。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无 —— 未新增或修改 `openspec/specs/` 下的能力文本）

## Impact

- 后端：`bug_manager/api.py`（批量写 + 列表报告定位）、`serializers.py`、`views.py`、`urls.py`；新增灰盒用例。
- 前端：`AppTable` 支持 `type: "selection"` 列；`bug-manager/index.vue`、`index.style.css`、`api.ts`、新增 `helpers/openBugReport.ts`；`BugDetailDrawer` 复用同一打开逻辑。
- 不改：BUG 分类与状态枚举、任务侧任何字段、同步逻辑。
