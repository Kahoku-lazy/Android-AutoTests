# 引擎

| 门禁 | 查什么 | 范围 | 结果 |
|---|---|---|---|
| ruff-engines-format | 格式 | `engines/` | 阻塞，CI python |
| ruff-engines-lint | 与平台同一份规则 | `engines/` | 阻塞，CI python |
| engines-agents-retirement | 三件退役事实 | 见下 | 阻塞，CI python |
| single-agent-constructor | `Agent(...)` 的位置 | `engines/**/*.py` | 阻塞，CI python |
| engines-agents-style | 工具命名、模块级 django import | `engines/` | 告警，仅本地 |

规则与 `ruff.toml` 见 [python.md](python.md)。

`engines-agents-retirement` 同时查三件：

1. `engines/device`、`engines/vision`、`engines/uart_log` 不得 import `engines.agents`、`engines.backend_bridge`、`engines.ae_harness`。
2. `backend/apps/knowledge_assistant` 与 `frontend/src/modules/knowledge-assistant` 不得存在。
3. `engines/agents` 不得存在；`engines`、`backend`、`tests`、`utils` 不得 import `engines.agents`。

import 只认行首的 `import` / `from`。

`single-agent-constructor` 只认名为 `Agent` 的调用。唯一允许的文件是 `engines/ae_harness/agents/creator.py`。

`engines-agents-style` 实际只有两条规则：

- `agents/tools/` 下的模块必须叫 `tool_*.py`。
- `engines/` 不得在模块级 import `django`、`apps`、`backend.apps`。函数体内的 import 不报。

脚本头写了 module-docstring，实现里没有这条规则。扫描跳过 `__pycache__`、虚拟环境，以及 `engines/agents/skills/**/skill-creator/**`。
