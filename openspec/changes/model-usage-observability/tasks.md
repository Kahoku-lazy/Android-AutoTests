## 1. 存储与写入

- [x] 1.1 新建 `model_observability` app 与 `ai_model_call_records` 表（微秒时间、4 类 token、模态 JSON、错误、三个索引）；验证：迁移生成并应用
- [x] 1.2 `record_model_call(payload)` 幂等写入，不触碰 `usage_ledger`；验证：落库校验脚本写入一行且重复调用不新增

## 2. 采集中间件

- [x] 2.1 `UsageMonitorMiddleware`：包 `on_model_call`，流式在末块取 usage，`finally` 落库；失败调用也落一行；验证：本地脚本实测 120/8/64 token 与 `{text:1,image:1}` 正确落库
- [x] 2.2 sink 注入：`apps.ready()` 注册，`create_agent` 仅在已注册时挂中间件；验证：未注册时中间件不进入链

## 3. 回归

- [x] 3.1 `python -m run check` 34/34 通过
- [x] 3.2 真实链路验收：重启后端后用 `create_agent` 跑一次真实 deepseek 调用，`ai_model_call_records` 新增一行（input 138 / output 15 / text 2 / 无错误）
