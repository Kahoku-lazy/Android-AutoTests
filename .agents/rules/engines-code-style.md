# engines 代码编写要求（规范原文）

本文是 engines 代码规范原文；**何时阅读由 `engines/AGENTS.md` 规定**，勿单独当作入口。

> 本文约束 `engines/` 下全部代码的**通用编写风格**。  
> 子目录规则已外置到 `.agents/docs/engines/**`（`engines/agents/` 于 2026-11-17 退役，不再有子 `AGENTS.md`）。  
> **冲突时以更具体目录的 AGENTS 为准**；命名等已被子文档明确的条目，以子文档为准。  
> 写/改代码前的阅读与检查流程见 [`engines/AGENTS.md`](../../engines/AGENTS.md)；自动化检查用技能：注释/docstring → [`.agents/skills/engines-docstring-check/`](../skills/engines-docstring-check/)，命名 / 禁 import → [`.agents/skills/engines-agents-style-check/`](../skills/engines-agents-style-check/)。

## 1. 适用范围

| 层级 | 路径 | 本文哪几节生效 |
|------|------|----------------|
| 全仓 Python（含 engines 之外） | 见 [`.agents/rules/python-docstring-style.md`](python-docstring-style.md) §1 | 注释规则**不再由本文定义**，见 §2 |
| 全 engines | `engines/**`（含 `ae_harness`、`device`、`uart_log`、`vision` 等） | §3–§5、§7 |
| 仅工具函数 | `engines/ae_harness/tools/**` | 另加 §6（工具函数 docstring 专规） |

注释规则的正文在 [`.agents/rules/python-docstring-style.md`](python-docstring-style.md)：2026-11-24 起全仓代码不写注释，只保留工具函数 docstring 与工具链指令，本文不重复细则。

功能架构、目录职责、工具必须经 `tools_config` 分配等，见 [`engines/AGENTS.md`](../../engines/AGENTS.md)，本文不重复展开。

## 2. 注释与文档字符串（2026-11-24 起：不写注释）

**全仓规则**见 [`.agents/rules/python-docstring-style.md`](python-docstring-style.md)；engines 侧只需记住三条：

1. **不写注释**：模块 docstring、类 / 函数 docstring、函数体内 `#` 注释一律不写；
2. **唯一例外——工具函数**（`engines/ae_harness/tools/**` 里被 `FunctionTool(...)` 注册的函数，以及 `engines/ae_harness/knowledge/tool.py` 的 `search_knowledge`）必须写「首行一句话摘要 + `Args:`」——这是交给模型的说明，细则见 §6；
3. **保留工具链指令**：`# noqa` / `# type: ignore` / `# pragma` / shebang 等必须保留；`silent-except` 门禁要求的痕迹用 `# silent-except` 标记，不写解释性注释。

模块职责、调试入口、能力清单写进 `.agents/docs/**`，不写进代码。

## 3. 模块划分与单一职责

1. **按业务域归文件**：同一业务能力放在同一个模块（`.py`）中，避免同域逻辑散落多处。  
   - 工具命名与归位以 [`ae_harness_tools_domain_tools.md`](../docs/engines/ae_harness_tools/ae_harness_tools_domain_tools.md) 为准：文件名 `tool_xxx.py`（例如 `tool_device.py`），按域放在 `engines/ae_harness/tools/<域>/`。  
   - **禁止**再使用已废弃示例名 `test_device.py` / `test_serial.py`。
2. **文件内再拆职责**：一个类 / 函数 / 组件只做一件事，内部元素紧密相关。可参考 `engines/backend_bridge/models/`：模型目录（`catalog.py`）与模型名发现（`discover.py`）分开，而不是堆进一个巨类。
3. **边界口诀**：  
   - 允许：一个 `.py` = 一个业务域，内部多个小类/函数各司其职。  
   - 禁止：无关业务塞进同一文件；禁止「为拆而拆」导致改一处要改十个文件。

## 4. 依赖与耦合

1. **模块之间依赖尽量少、尽量简单**；改一处不应轻易牵连一大片。
2. 优先依赖稳定、靠近本域的接口；避免循环导入与跨层乱引用。
3. 新增跨包依赖前，先确认是否已有配置入口或门面（agents 侧如 `role_sys_prompts` / `tools_config` / `config.models`）。

## 5. 异常（通用）

1. 异常只用内置类型（`ValueError` / `RuntimeError` / `TypeError` / `SystemExit`）或仓库 / 框架**既有**类型（如 `DeveloperOrientedException`、`FrozenInstanceError`）。
2. **禁止**在 engines 内随意新增自定义异常类；确有需要时先在对应子目录 AGENTS 中立项约定。
3. **不再要求**把 `raise` 写进 docstring 的 `Raises:` 段（与全仓规范 §3「其余位置默认不写注释」一致）；失败面由异常类型本身与工具返回契约表达。

## 6. 工具函数专规（仅 `engines/ae_harness/tools/**`）

1. **工具函数**（`engines/ae_harness/tools/<域>/tools.py` 等，被 `FunctionTool(...)` 注册的函数）：docstring **首行摘要**就是模型可见的工具说明（实测：AgentScope `FunctionTool` 取首行摘要作 `description`、取 `Args:` 作参数说明；`Raises:` 不进入模型侧）。因此工具函数**必须**写「首行摘要 + `Args:`」，`Args:` 覆盖每个参数。
2. **公开入口**（如 `Agent.reply` / `reply_stream` / `interrupt`（及语音 session））：按全仓规范 §3（其余位置默认不写）不写 docstring；失败面由异常类型表达，不再要求 `Raises:`。
3. 工具文件命名、经门面函数分配（`build_adb_tools()` / `build_adb_readonly_tools()`）、禁止业务代码直接 `import` 绑工具等，见 [`engines/AGENTS.md`](../../engines/AGENTS.md) 与 [`ae_harness_tools_domain_tools.md`](../docs/engines/ae_harness_tools/ae_harness_tools_domain_tools.md)。

## 7. 建议一并遵守（通用）

1. **类型注解**：新增 / 改动的公开函数与方法应标注参数与返回类型；逐步补齐旧代码，不做无关大扫除。
2. **日志**：用项目既有 logging 方式；避免在库代码里用 `print` 打业务日志。
3. **测试**：行为变更应有对应测试（优先既有 `tests/` 布局）；不要把测试文件塞进业务包当正式模块。
4. **功能开发**：涉及新能力或跨模块行为变更时，仍遵循仓库根目录 AGENTS / OpenSpec 流程（若根文档有要求）；**局部风格与 docstring 修复**可不走 OpenSpec，但不得借机扩大范围。
5. **本地风格检查**：按 [`engines/AGENTS.md`](../../engines/AGENTS.md)「AI 阅读与检查流程」使用技能 [`.agents/skills/engines-docstring-check/`](../skills/engines-docstring-check/)（`python -m scripts.docstrings check`，查注释/docstring 合规）与 [`.agents/skills/engines-agents-style-check/`](../skills/engines-agents-style-check/)（`python -m scripts.check_engines_agents_style`，查命名 / 禁 import）。两个检查器都只覆盖机械化子集；过检 ≠ 整份规范合规。

## 8. 修订说明（相对旧版）

- **2026-11-24 注释方案全仓化**：模块头 4 字段模板正文迁至 [`python-docstring-style.md`](python-docstring-style.md)，适用范围从 `engines/**` 扩到全仓在册 Python 代码（排除 Django 固定脚手架与非产品代码）；本文 §2 变为指针，§6 范围由 `engines/agents/**` 更正为 `engines/ae_harness/tools/**`。变更单：`openspec/changes/archive/2026-11-26-repo-wide-python-docstring`。
- **2026-11-24 注释收敛**：模块头只保留 4 字段（模块功能 / Python 调试 / 时间 / 测试），删除 `文件名`、`路径`、`作者`、`版本`、`修改时间`、`类型`、`简介说明`、`关联模块`；函数 / 类 / 行内注释默认不写，仅工具函数保留「首行摘要 + `Args:`」；`Raises:` 不再强制。存量代码不迁移，检查器只对新写 / 改动的文件生效。
- 修正工具示例名为 `tool_device.py` / `tool_serial.py`，与当时的 `engines/agents/` 子索引一致（该目录已于 2026-11-17 退役，现行规则见外置模块文档）。  
- 区分全 `engines` 通用规则与 `agents` 专规。  
- 写明与子目录 `AGENTS.md` 的优先级。  
- 澄清「一域一文件」与「单一职责」的边界，避免互相打架。  
- 规范原文迁至本文件；何时阅读 / 何时用检查技能由 `engines/AGENTS.md` 规定。
