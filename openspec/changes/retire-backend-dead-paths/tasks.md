## 1. 身份与看板口径

- [x] 1.1 `device_pool` 锁定只取 `request.user_id`，丢弃请求体 `user_id`。验证：灰盒用例断言伪造编号不落库，未登录返回 401。
- [x] 1.2 看板任务数、活动流与工作流进度只含当前用户创建的 `assistant_sop` 任务；账本 token 与费用仍为全表。验证：两个用户各建一条任务后，各自统计与活动互不可见，费用合计仍含双方账本行。

## 2. 去掉 AIAgent 调度残骸

- [x] 2.1 调度、运行与取消超时函数去掉 `agent_id`，两处派发改为单参数调用。验证：全仓不再出现 `spawn_task_thread(task_id, 0)`，现有任务取消用例通过。
- [x] 2.2 提交序列化器删除 `agent_id`，缺少工作流时提示选择工作流。验证：只带 `agent_id` 的提交被拒绝，带已发布 `workflow_id` 的提交成功。
- [x] 2.3 删除 `task_stats_by_agent`、`assistant_names_by_agent`、`add_usage_hourly`、两份无调用计价函数、`get_user_id_from_token` 与空的 `deepseek_billing.py`。验证：全仓引用搜索为空，`ruff check` 通过。
- [x] 2.4 删除前端无调用方的 `TaskSubmitPayload` 与 bug 类型未使用的 `agent_id`。验证：`frontend` 的类型检查通过。

## 3. 删除小时用量表

- [x] 3.1 删除 `TaskUsageHourly` 模型并生成删除 `task_usage_hourly` 的迁移。验证：`makemigrations --check` 无新增差异，迁移可反向建回空表。
- [x] 3.2 确认任务费用仍从 `usage_ledger` 汇总。验证：现有任务失败报告用例里的费用断言不变。

## 4. 写库入口收口

- [x] 4.1 任务异常终态改为 `task_list.api.claim_terminal`，runner 不再直接 `save`，也不再 import `usage_ledger.pricing`。验证：失败任务的状态、结果与费用与改前一致。
- [x] 4.2 `ai_assistant` 视图对日志票据与附件的调用改走本 App `api.py`。验证：日志票据与附件的现有接口用例通过。
- [x] 4.3 `model_config` 的目录查询改为私有函数，外部只拿 api 的 DTO。验证：模型配置列表与读取用例通过，跨 App 不再 import `services.catalog`。

## 5. 枚举与规则

- [x] 5.1 删除六个无引用状态枚举及 `ALL_STATUS_ENUMS` 对应项，并把枚举发现下限改为实际数量。验证：`tests/arch/unit/test_ssot_enum_strenum.py` 通过。
- [x] 5.2 更新 `task-list.md` 与 `report-generator.md`：空账单文件不存在，`/api/reports/` 的列表、文档与媒体端点是现行读口。验证：两份规则不再指向已删除文件，也不再否定现行报告路由。

## 6. 关单

- [x] 6.1 跑 `python manage.py check`、相关路径 `ruff check`、`python utils/gen_arch_stats.py --check-boundaries`，以及 `python -m pytest -c tests/pytest.ini -m "unit or integration or api"` 的相关用例。验证：四项均通过。
