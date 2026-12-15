## Why

`add-serial-log-search-tool` 落地时小助手适配器 import 了 `backend.apps.serial_log.api` 与 `engines.uart_log.query`，触发 `.linting` 依赖门禁；同时 `ae_harness` 被禁止 import 其它引擎包与 `utils`。按需求方口径，模型只需要读取本地已落盘的串口日志，不干涉平台实时写日志过程，也不需要来源、监听开关、是否监听这些动态数据——日志目录名直接写在技能里，由调用方传给工具。

## What Changes

- 检索核心搬入 `engines/ae_harness/tools/serial_log/`，只依赖标准库；`engines/uart_log/query.py` 删除，`uart_log` 回归「只采集与落盘」。
- 两个工具都新增必填 `directory` 参数（相对仓库根、必须落在 `logs/` 子树内），模型按技能里的 `logs/serial_logs` 传入；拒绝绝对路径、`..`、`logs/` 之外的目录，返回 `bad_directory` 结论。
- `list_serial_logs` 改为扫描该目录下匹配 `{SKU}_{port}.log`（含 `.1/.2/.3` 轮转备份）的文件，返回端口、SKU、文件数、总字节、覆盖起止时间、最近写入；**移除**来源（配置/自定义）、监听开关、是否正在监听三个动态字段。
- 删除 `assistant_threads._LogPort`、`card_agent`/`thread_run`/`skill_tools` 的 `log_port` 透传、`serial_log.api.list_port_specs()`；小助手不再依赖 serial_log / uart_log，`.linting` 不改。
- 技能正文写明日志目录 `logs/serial_logs`；修复 `query.py` 3 处 `except OSError: continue` 的 silent-except 门禁。
- **BREAKING**：`serial-log-search-tool` 主规格的列表字段要求收窄为纯文件信息；`search_serial_log` 新增必填 `directory` 入参。

## 关联文档

无关联 PRD。需求方口述的返工口径（模型只读本地已保存日志、目录由技能给出、不需要动态元数据）。

## Capabilities

### New Capabilities

### Modified Capabilities

- `serial-log-search-tool`: 列表工具改为纯文件信息（去掉来源/监听开关/是否监听）；检索与列表工具新增 `directory` 入参及目录边界校验；只读约束只针对本地已落盘文件。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码（engines） | 新增 `engines/ae_harness/tools/serial_log/query.py`，改 `engines/ae_harness/tools/serial_log/tools.py`、`engines/backend_bridge/agents/{skill_tools,card_agent,thread_run}.py`、技能 `serial-log-analysis/SKILL.md`；删除 `engines/uart_log/query.py` |
| 代码（backend） | 删除 `backend/apps/ai_assistant/services/assistant_threads.py` 的 `_LogPort` 与 `log_port` 传参；删除 `backend/apps/serial_log/api.py` 的 `list_port_specs` |
| API / DB / 前端 | 不改 HTTP 接口、表结构、前端；`.linting` 不改 |
| 测试 | 更新 `tests/serial_log/integration/test_serial_log_search.py`、`tests/ai_assistant/integration/test_serial_log_skill_assembly.py`，新增目录越界/命名解析用例 |
| 文档 | 同步 `.agents/docs/glossary/engines.md` 与 `.agents/rules/engines/module-rules/uart-log.md` |
