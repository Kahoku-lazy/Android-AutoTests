## Why

现在只有「轮次级」的 token 汇总（事件流汇总后写 `ai_usage_records`），看不到「每一次模型调用」的输入/输出/缓存 token 与输入模态；出问题（为什么这次贵、图片进没进模型）时无法定位。

## What Changes

- 新建独立 app `model_observability`，表 `ai_model_call_records`：每次模型调用一条记录（微秒时间、耗时、4 类 token、输入模态计数、模型与配置标识、错误），**不参与定价**。
- 引擎新增 `UsageMonitorMiddleware`：在 `on_model_call` 上包一次调用，取 `messages` 数模态、取末块 `ChatUsage` 拿 token；通过注入的 sink 落库（引擎不 import django）。
- `create_agent` 在 sink 已注册时自动挂载该中间件，助手对话、工作流任务、执行器三条链路同时生效。

## 关联文档

无关联 PRD。依据：`temps/token-usage-monitor-plan.md` 与 `temps/model-config-architecture.html`（05 数据架构）。

## Capabilities

### New Capabilities

- `model-usage-observability`: 逐次模型调用的 token 与输入模态观测，与计价账本解耦。

### Modified Capabilities

（无）

## Impact

| 面 | 影响 |
| --- | --- |
| 代码 | 新增 `backend/apps/model_observability/`；`engines/ae_harness/middleware/usage_monitor.py`；`creator.py` 挂载 |
| API | 无新增对外接口 |
| DB | 1 个迁移：新表 `ai_model_call_records` |
| 测试 | 落库校验：中间件一次调用写一行，token 与模态与输入一致 |
