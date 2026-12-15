## 1. 检索核心搬迁与目录边界

- [x] 1.1 把 `engines/uart_log/query.py` 搬为 `engines/ae_harness/tools/serial_log/query.py`：只依赖标准库，去掉 `utils.logs` import；路径由 `directory` 参数给出，文件名为 `{SKU}_{port}.log` 与 `.N` 备份，SKU 清洗规则与 `safe_sku` 对齐。验证：`python -m pytest -c tests/pytest.ini tests/serial_log/integration/test_serial_log_search.py -q` 通过。
- [x] 1.2 新增 `directory` 参数解析与边界校验：必填、相对路径、拒绝 `..`、解析后必须位于仓库 `logs/` 子树且为存在目录；失败返回 `conclusion=bad_directory`。验证：目录越界测试用例通过。
- [x] 1.3 `list_serial_logs(directory)` 改为按目录扫描文件，返回 `port / sku / files / bytes / coverage / last_write`，去掉来源、监听开关、是否监听字段；`search_serial_log` 的文件归属从目录文件名解析，不查库/平台接口。验证：列表与检索测试通过。
- [x] 1.4 3 处 `except OSError: continue` 补 `# silent-except`；删除 `engines/uart_log/query.py`。验证：`python -m utils.check_gates --only silent-except,engines-agents-style,boundary` 通过。

## 2. 工具与装配

- [x] 2.1 `engines/ae_harness/tools/serial_log/tools.py`：删除 `SerialLogPort` 注入，两个工具改为 `list_serial_logs(directory)` 与 `search_serial_log(directory, ...)`，docstring 首行 + `Args:` 覆盖全部参数。验证：工具测试通过，`python -m utils.check_gates --only engines-agents-style` 通过。
- [x] 2.2 `skill_tools.py` / `card_agent.py` / `thread_run.py` 删除 `log_port` 形参、透传与 `serial_log` 域 builder 的 port 传参。验证：`tests/ai_assistant/integration/` 挂载用例通过。
- [x] 2.3 `SKILL.md` 写明日志目录 `logs/serial_logs`、两个工具都传 `directory`、不再提监听状态；`backend/apps/serial_log/api.py` 删除 `list_port_specs` 与 `__all__` 项；`backend/apps/ai_assistant/services/assistant_threads.py` 删除 `_LogPort` 与 `log_port` 传参。验证：`grep` 无残留引用，`python -m utils.check_gates --only linting` 通过。

## 3. 测试与门禁

- [x] 3.1 更新 `tests/serial_log/integration/test_serial_log_search.py`：目录参数、越界拒绝、列表纯文件字段、文件名解析、轮转备份、三模式/上限/覆盖边界/只读等原有用例；删除 `list_port_specs` 测试。验证：pytest 通过。
- [x] 3.2 更新 `tests/ai_assistant/integration/test_serial_log_skill_assembly.py`：删除 `_LogPort` 适配器测试与 `FakeLogPort`，工具调用传 `directory`；保留技能可见、勾选挂载、未勾选不挂、任务角色不含日志工具的断言。验证：pytest 通过。
- [x] 3.3 跑门禁：`python manage.py check`、`ruff check` / `ruff format --check`（改动路径）、`python -m pytest -c tests/pytest.ini tests/serial_log tests/ai_assistant -q`、`python utils/gen_arch_stats.py --check-boundaries`、`python -m utils.check_gates --only linting,silent-except,engines-agents-style,boundary`。验证：全部通过。

## 4. 文档与规格收口

- [x] 4.1 同步 `.agents/docs/glossary/engines.md`：`uart_log` 恢复只采集与落盘，注明 AI 只读日志检索工具在 `ae_harness` 的 serial_log 工具域、读本地已落盘文件。验证：重读条目与代码归属一致。
- [x] 4.2 同步 `.agents/rules/engines/module-rules/uart-log.md`：职责改为只做采集与落盘。验证：重读该文件。
- [x] 4.3 归档本变更并按 REMOVED/MODIFIED 契约同步主规格（`serial-log-search-tool`）。验证：`openspec archive rework-serial-log-tool-local-read --yes --json` 成功，`openspec validate serial-log-search-tool --strict` 通过。
