## Why

平台已持续把无线串口盒推来的日志落盘到 `logs/serial_logs/{SKU}_{端口}.log`，但 AI 一侧没有任何读口：`read_device_log` / `check_device_log` 随 `engines/agents` 退役，过期规格却还挂着；现有唯一的读接口 `GET /api/serial-log/ports/{port}/lines/` 只给尾部 N 行，没有时间、正则、SKU 过滤，也不看轮转备份。实测日志 99.9% 是 3 秒心跳（36723 行里 36681 行同一条），排查现场靠把全文塞给模型既费上下文又看不出动作。需要给 AI 一个「按 SKU + 时间区间 + 正则」的只读检索工具。

## What Changes

- 新增只读工具 `list_serial_logs()`：列出已登记串口端口的端口 / SKU / 来源 / 监听状态 / 文件数与总字节 / 覆盖起止时间 / 最近写入；不写库、不触发 reconcile。
- 新增只读工具 `search_serial_log(sku, port, pattern, start, end, mode, limit, context, exclude, ...)`：按 SKU（或端口）+ 时间区间 + 正则检索日志；`mode` 支持 `lines`（命中原文）/ `count`（命中数与分桶）/ `stats`（模板聚类频次）；支持 `exclude` 噪声黑名单与扫描/返回上限；时间支持 6 类写法；失败一律以结论码信封返回，不抛异常。
- 检索核心落在 `engines/uart_log/query.py`（时间解析、覆盖探测、按行首时间二分定位、正则扫描、限流）；工具声明在 `engines/ae_harness/tools/serial_log/`，经注入的 port 对象取能力（保持 `ae_harness` 不 import 底座、`engines` 不 import django）。
- 新增平台技能 `serial-log-analysis`，以「新建 / 编辑小助手时勾选技能」的方式启用；不往「工具域」下拉加选项，不装配任务三角色。
- 后端新增 `_LogPort` 适配器与 `serial_log.api` 只读查询口（不写库）。
- **BREAKING**：退役过期的 `device-log-read-tool` 规格——它描述的 `read_device_log` / `check_device_log` 在代码中已不存在，不再作为契约被引用。

## 关联文档

无关联 PRD。需求为需求方口述的 AI 工具新增（「让 AI 用正则按 SKU / 时间查平台采集的串口日志」），无既有需求编号；方案取舍见本变更 `design.md`。

## Capabilities

### New Capabilities

- `serial-log-search-tool`: AI 可配置的只读串口日志检索能力——两个工具的参数契约、时间写法、三种模式、结论码、覆盖边界、只读约束，以及技能 `serial-log-analysis` 的挂载方式。

### Modified Capabilities

- `device-log-read-tool`: 整份退役（其 CHANGELOG 描述的两个工具均已不在代码中），新能力改由 `serial-log-search-tool` 承接。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码（engines） | 新增 `engines/uart_log/query.py`、`engines/ae_harness/tools/serial_log/{__init__,tools}.py`、技能 `engines/backend_bridge/skills/platform/serial-log-analysis/SKILL.md`；改 `engines/backend_bridge/agents/{skill_tools,card_agent,thread_run}.py`（域注册 + `log_port` 透传） |
| 代码（backend） | 改 `backend/apps/ai_assistant/services/assistant_threads.py`（`_LogPort` 适配器）、`backend/apps/serial_log/api.py`（只读查询口） |
| API / DB | 不新增 HTTP 接口，不新增表 / 字段；小助手配置页的「技能」列表自动出现新技能 |
| 前端 | 无改动（复用既有技能勾选器） |
| 规格 | 新增 `serial-log-search-tool`；退役 `device-log-read-tool` |
| 测试 | 新增 `tests/serial_log/integration/` 功能灰盒（技能 / 工具 / 检索链路，`tests/` 口径不收单元测试）；补 `tests/ai_assistant/integration/**` 的技能可见与工具挂载用例 |
| 范围外 | 日志按天切分与保留策略（另立变更）；任务三角色装配；`utils/logs.py` 轮转参数 |
