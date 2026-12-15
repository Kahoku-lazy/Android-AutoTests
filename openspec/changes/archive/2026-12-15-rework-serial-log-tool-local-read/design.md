## Context

见 proposal.md - Why。现状：`engines/uart_log/query.py` 承担检索核心，`backend/apps/ai_assistant/services/assistant_threads.py` 的 `_LogPort` 把 `serial_log.api` / `engines.uart_log.query` 注入 `ae_harness` 的 `serial_log` 工具域，被 `.linting` 判为未声明依赖。`.linting` 另有 `ae-harness-isolation`：`engines.ae_harness` 不得 import `engines.uart_log`、`utils` 等其它包。

## Goals / Non-Goals

**Goals:**

- 工具只读本地已落盘日志目录；不依赖数据库、平台开关、`serial_log` / `uart_log` 模块。
- 不修改 `.linting`，小助手不再 import 串口日志/采集模块。
- 目录由模型按技能约定传入，并在工具内做安全边界校验。

**Non-Goals:**

- 不引入平台动态数据（来源、监听开关、是否监听）。
- 不改日志写入器、保留策略、前端、任务三角色装配。

## Decisions

### D1 检索核心搬进 `engines/ae_harness/tools/serial_log/`

- `query.py` 只依赖标准库，放在 `serial_log` 工具域内；工具通过同包相对 import 调用。
- 不能留在 `engines/uart_log/query.py`：`ae_harness` 不得 import 其它引擎包或 `utils`（`.linting` `ae-harness-isolation`），而 `ai_assistant` 也不得 import `uart_log`。
- 备选：改 `.linting` 放行 `ai_assistant → serial_log.api / engines.uart_log` —— 涉及依赖边界变更需走变更申请，且需求方已明确只要本地日志，不取。

### D2 目录由调用方传入，工具只做边界校验

- `directory` 必填，取相对仓库根目录的路径（技能约定 `logs/serial_logs`），不写成工具默认值。
- 工具校验：非空、相对路径、无 `..` 段；解析后的真实路径必须位于仓库 `logs/` 子树内且为已存在目录；否则返回 `conclusion=bad_directory`。
- 仓库日志根用 `Path(__file__).resolve().parents[4] / "logs"` 作为唯一锚点（`engines/ae_harness/tools/serial_log/query.py` 向上 4 层）；不复制 `{SKU}_{port}.log` 的命名规则来源之外的东西：文件名解析规则在该工具内按既有命名实现。
- 备选：信任模型传入的任意目录 —— 会变成任意 `.log` 文件读取器，有路径穿越/越界读取风险，不取。

### D3 纯文件信息列表

- `list_serial_logs(directory)` 扫描目录内 `{SKU}_{port}.log` 与 `.N` 备份，按 `(sku, port)` 聚合，输出 `port / sku / files / bytes / coverage / last_write`。
- 不查库、不查监听状态，不返回来源与监听字段；`list_port_specs` 删除。

### D4 删除注入链

- `assistant_threads.py` 删除 `_LogPort` 与 `_turn` 中的 `log_port`；`card_agent.py` / `thread_run.py` / `skill_tools.py` 删除 `log_port` 形参与透传；`serial_log.api.list_port_specs` 与 `__all__` 项删除。
- 技能内容更新：两个工具都传 `directory="logs/serial_logs"`。

### D5 silent-except 门禁

- `query.py` 3 处 `except OSError: continue` 加 `# silent-except` 标记（同 `receiver.py` 既有写法），不改变容错语义。

## 模块防火墙自检

- 新依赖：`ae_harness` 内部相对 import（同包 `query.py`），无跨包；`assistant_threads` 不再 import `serial_log` / `uart_log`，不新增任何 `.linting` 边。
- 无写库、无新表字段、无 HTTP 接口变更；只读文件。
- `uart_log` 恢复只做采集与落盘；`serial_log` 模块维持端口登记、开关台账、查询 API 与页面。

## Risks / Trade-offs

- [文件命名规则在工具内再实现一份，可能与 `utils.logs.capture_file_path` 漂移] → 用测试断言工具从目录读取的文件名与 `utils.logs` 生成的一致；`safe_sku` 规则手工对齐。
- [模型传错目录/路径穿越] → 相对路径 + `logs/` 子树校验，越界返回 `bad_directory`。
- [平台轮转导致读到一半报错] → 按打开时大小快照、`OSError` 跳过该文件（`# silent-except`）。
- [`list_serial_logs` 失去监听状态，模型可能误以为端口没在采集] → 技能正文写明这是本地文件视角、可查覆盖窗口。

## Migration Plan

- 无迁移。改动即生效；回退：还原 `engines/uart_log/query.py`、`_LogPort` 与 `log_port` 透传并恢复 `list_port_specs`（即回到上一个提交）。
