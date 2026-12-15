## 1. 检索核心（engines/uart_log/query.py）

- [x] 1.1 新增 `engines/uart_log/query.py`：时间解析覆盖 `YYYY-MM-DD HH:MM:SS,mmm` / `.mmm` / 只到秒 / `YYYY/MM/DD` / 仅日期 / 仅时刻（当天）/ 相对 `-30m|-2h|-3d`，统一归一化为 `YYYY-MM-DD HH:MM:SS,mmm` 字符串；仅日期 `start` → `00:00:00,000`、`end` → `23:59:59,999`；解析失败返回 `bad_time`。验证：`tests/serial_log/integration/test_serial_log_search.py` 覆盖 6 类写法与非法时间用例通过。
- [x] 1.2 在同文件实现候选文件定位（`utils.logs.capture_file_path` 拼 base 与 `.1/.2/.3` 备份）、首末行时间探测、字节偏移二分定位起始行、按区间顺序扫描与尾部倒读；未知 SKU / 未登记端口 / 文件缺失返回可读结论不抛异常。验证：用真实轮转备份覆盖的时段能命中；`tests/serial_log/integration/` 对应用例通过。
- [x] 1.3 实现 `lines` / `count` / `stats` 三种模式与 `exclude`、`limit`（≤200）、`max_scan_lines`、`range_too_wide`（>1 天且无 `pattern` 的 `lines` 请求）、`truncated` 标记；`lines` 倒序且同毫秒同来源合并；`stats` 归一化数字/十六进制/时间戳后聚类取 Top N；非法正则返回 `bad_regex`；未知 `mode` 报错不默认。验证：`tests/serial_log/integration/` 对应场景用例通过。
- [x] 1.4 只读性自检：`query.py` 不 import django / `apps.*`，不写文件、不碰监听开关、不建连接；`ae_harness` 对 `engines.uart_log` 零 import。验证：`python -m utils.check_gates --only engines-agents-style` 与 `python utils/gen_arch_stats.py --check-boundaries` 通过。

## 2. 工具与技能装配（engines）

- [x] 2.1 新增 `engines/ae_harness/tools/serial_log/{__init__,tools}.py`：`SerialLogPort` Protocol（`_list_logs` / `_search_logs` 两个异步方法）+ `list_serial_logs`、`search_serial_log` 两个 `FunctionTool`（`is_read_only=True`、静态 `PermissionDecision` ALLOW），函数 docstring 含首行摘要 + `Args:`；失败一律 JSON 信封不抛异常。验证：`python -m pytest -c tests/pytest.ini tests/serial_log/integration -q` 通过。
- [x] 2.2 `engines/backend_bridge/agents/skill_tools.py` 的 `_DOMAINS` 注册 `serial_log`（`all` 与 `readonly` 均返回同一组只读工具），`build_skill_tools` 增加 `log_port=None` 并传给 builder；不改 `ae_harness/tools/catalog.py` 与 `tool_selection.KIND_DOMAINS`。验证：技能 frontmatter 校验（`list_skills`）通过，且「工具域」下拉不含 serial_log。
- [x] 2.3 `engines/backend_bridge/agents/card_agent.py`（`build_card_agent(..., log_port=None)`）与 `engines/backend_bridge/agents/thread_run.py`（`thread_agent(..., log_port=None)`）透传 `log_port`。验证：`tests/ai_assistant/integration/` 挂载用例通过。
- [x] 2.4 新增技能 `engines/backend_bridge/skills/platform/serial-log-analysis/SKILL.md`：frontmatter `name: serial-log-analysis`、非空 `description`、`tools: [{domain: serial_log, preset: all}]`；正文写清先 `list_serial_logs` 看清 SKU/端口/覆盖，再 `stats`/`count` 探路、`lines` 加 `pattern`/`exclude`；覆盖越界按 `no_coverage` 如实告知；只读、不碰监听开关。验证：`GET /api/ai/skill-catalog/` 可见该技能（测试内断言）。

## 3. 后端适配（backend）

- [x] 3.1 `backend/apps/serial_log/api.py` 新增只读 `list_port_specs()`：合并配置源与 `sl_log_ports` 现存行，返回 `{port, sku, origin, enabled}`，绝不 CREATE/UPDATE；不调 `ensure_log_ports` / `reconcile`。验证：`tests/serial_log/integration/` 断言调用后库内端口行数不变。
- [x] 3.2 `backend/apps/ai_assistant/services/assistant_threads.py` 新增 `_LogPort` 适配器（经 `sync_to_async` 调 `serial_log.api.list_port_specs` 与 `engines.uart_log.query`），`_turn` 传入 `log_port=_LogPort(user_id)`。验证：工具调用链路挂载与结果信封的 `tests/ai_assistant/integration/` 用例通过。

## 4. 测试与门禁

- [x] 4.1 新增 `tests/serial_log/integration/test_serial_log_search.py`（功能灰盒，不建 unit 目录）：覆盖 spec 的时间写法、三模式、排除、上限、覆盖边界、只读、非法输入等场景，用临时日志文件构造。验证：`python -m pytest -c tests/pytest.ini tests/serial_log/integration/test_serial_log_search.py -q` 通过。
- [x] 4.2 补 `tests/ai_assistant/integration/` 用例：技能 `serial-log-analysis` 在技能目录可见；勾选后装配两个工具、未勾选不装配；任务角色工具子集不含日志工具。验证：对应 pytest 通过。
- [x] 4.3 跑门禁：`.\.venv\Scripts\python.exe manage.py check`、`ruff check`（改动路径）、`python -m pytest -c tests/pytest.ini tests/serial_log tests/ai_assistant -q`、`python utils/gen_arch_stats.py --check-boundaries`、`python -m utils.check_gates --only engines-agents-style` 全过。
- [x] 4.4 真机日志核验（用现有 `logs/serial_logs/H6810_7005.log*`，临时脚本放 `temps/`）：`16:34:05~16:34:10` 返回区间命中、`2026/10/13~2026/10/15` 返回 `no_coverage` 且带实际覆盖、`stats` 把心跳聚成一条高频模板、`exclude` 后只剩真实日志；记录实测结果。

## 5. 规格与文档收口

- [x] 5.1 归档时同步主规格：按 `specs/device-log-read-tool/spec.md` 的 REMOVED 契约移除 `openspec/specs/device-log-read-tool/`，由 `serial-log-search-tool` 新主规格承接。验证：`openspec validate add-serial-log-search-tool --strict` 通过（归档阶段执行）。
- [x] 5.2 同步 `.agents/docs/glossary/engines.md` 的 `uart_log` 职责口径：补上「日志文件检索」一项，并保留 `serial_log` 模块管查询 API / 开关台账 / 页面的划分。验证：重读该术语条目与代码归属一致。
