# engines AGENTS.md

> 层级：根 [AGENTS.md](../AGENTS.md) → [engines-code-style.md](../.agents/rules/engines-code-style.md) → **本文件** → [module-rules](../.agents/rules/engines/module-rules/)
> 进入 engines 任务先读本文件。改某个包之前再读同名 `module-rules`。目录和接口以代码为准。
> 平台分工是前端展示、后端通道与记账、engines 出能力。根 AGENTS 没有另写架构定位。

## 职责

`engines/` 是可替换引擎层：设备控制、串口日志、视觉 OCR、智能体运行时。导入边界：零 `apps.*`、零 `django.*`，业务工具经注入。

- `ae_harness/`：Agent 原语层。提供 `create_agent`、工具、事件记录与报告渲染、中间件、SOP 抽象、只读知识检索。不定义角色，不保存提示词，不保存流程。控制台入口已删除。
- `eval/`：评测原语层，封装 deepeval（裁判模型、评测方法目录、`evaluate()`、官方看板）。不认平台角色，不落库。全仓只有这里 import deepeval。与 `ae_harness` 同级且互不 import。
- `backend_bridge/`：平台侧智能体角色的唯一落点，给后端任务和前端卡片用。在 `ae_harness` 上装配，并承接事件落库、运行取消、报告与用量。
- `device/`：设备引擎，对外入口是 `action`。
- `uart_log/`：串口日志采集与处理。
- `vision/`：页面文本识别（OCR），主要供引擎侧工具调用。

**依赖方向只有一条**：`backend/` →（注入）→ `engines/backend_bridge/` → `engines/ae_harness/`。`device/`、`vision/`、`uart_log/` 是底座，**不得**反向依赖 `backend_bridge` 或 `ae_harness`；需要写过程日志时经 `utils.logs`。

`engines/agents/` 已于 2026-11-17 退役，目录不得重建。

`engines/utils` 没有单独的跨包规则，按本文件执行。新的跨包边界写进 [module-rules](../.agents/rules/engines/module-rules/)。

## 红线（禁止）

- **禁止**跳过本文件与下方「AI 阅读与检查流程」直接改 `engines/**` 代码。
- **禁止**恢复 `engines/agents/` 为包：平台角色一律经 `backend_bridge` 装配，原语一律来自 `ae_harness`。
- **ae_harness 角色**：只经 `agents/creator.create_agent` 创建；**禁止**在别处直接构造 `Agent(...)`，禁止新增第二种创建入口。
- **ae_harness 工具**：实现放 `tools/<域>/`，由该域门面函数分配（设备域 `build_adb_tools()`、只读 `build_adb_readonly_tools()`）；**禁止**业务代码直接 `import` 工具实现绑到角色。
- **提示词**：平台角色的系统提示词由调用方传入正文，来源是运营配置库，不读本地 md。`ae_harness` 不得再维护角色提示词文件，也不得把整段提示词硬编码进装配代码。
- **禁止** `device/`、`vision/`、`uart_log/` 反向依赖 `backend_bridge` 或 `ae_harness`。
- **禁止**在 engines 内随意新增自定义异常类（确有需要须先在对应子 AGENTS 立项）。
- **禁止**无关业务塞进同一文件；避免强依赖扩散与循环导入（细则见规范原文 §3 / §4）。

## AI 阅读与检查流程（必读）

改 `engines/**` 之前，先读 [engines-code-style.md](../.agents/rules/engines-code-style.md) 里和本次改动相关的章节。只读分析、不改代码时可以不读这份风格正文；读代码前先用下面的 `read` 拿签名和结构。

过检不等于整份规范合规。两个技能各管一段：

| 场景 | 技能 | 命令（在技能目录执行） |
| --- | --- | --- |
| 读代码前取签名；改完查工具函数 docstring | [engines-docstring-check](../.agents/skills/engines-docstring-check/SKILL.md) | `python -m scripts.docstrings read --changed`（或 `--path engines/...`）；改完用 `python -m scripts.docstrings check`（默认只查 git 改动行） |
| 命名 / 禁 import / 门禁机械化项 | [engines-agents-style-check](../.agents/skills/engines-agents-style-check/SKILL.md) | `python -m scripts.check_engines_agents_style` |

全仓不写注释，规则在 [python-docstring-style.md](../.agents/rules/python-docstring-style.md)。例外：`engines/ae_harness/tools/**` 的工具函数必须写首行摘要和 `Args:`，这是交给模型的说明，不得删。这条也写在 engines-code-style.md §6。

改 Agent 装配或目录职责时，另读 [ae-harness.md](../.agents/rules/engines/module-rules/ae-harness.md) 和 [backend-bridge.md](../.agents/rules/engines/module-rules/backend-bridge.md)。改 device / uart_log / vision 时读同目录下的同名文件。

门禁：`python -m utils.check_gates --only engines-agents-style`。
