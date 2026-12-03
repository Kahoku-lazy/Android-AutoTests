# engines 代码风格

何时读、何时检查，以 [`engines/AGENTS.md`](../../engines/AGENTS.md) 为准。注释正文在 [`python-docstring-style.md`](python-docstring-style.md)，这里不重复。

## 写代码

- 同一业务域放同一个模块。工具按域放 `engines/ae_harness/tools/<域>/`，经该域门面函数挂到角色。不把无关业务塞进同一文件，也不为了拆分拆到改一处要改十个文件。
- 依赖只加向已有门面或配置入口。不新增循环导入，不让 `device`、`vision`、`uart_log` 反向依赖 `backend_bridge` 或 `ae_harness`。
- 异常只用内置类型，或这七个既有类型：`AdbError`、`SopSpecError`、`BudgetExceeded`、`RunCancelled`、`ToolSelectionError`、`EngineConnectError`、`SystemNotSupported`。再新增一类，先改本句白名单。
- 公开函数补参数和返回类型。不借补类型做无关清扫。
- 库代码用既有 logging，不用 `print` 打业务日志。
- 行为变更补 `tests/` 里的用例。测试文件不放进业务包。
- 局部风格修复不开 OpenSpec，也不借机改无关行为。

## 工具函数

`engines/ae_harness/tools/**` 中被 `FunctionTool(...)` 注册的函数，必须写首行摘要和 `Args:`。AgentScope 用首行做工具说明，用 `Args:` 做参数说明。不写 `Raises:`。

公开入口按全仓规则不写 docstring。失败用异常类型和工具返回值表达。

## 检查

```text
cd .agents/skills/engines-docstring-check
python -m scripts.docstrings check

cd .agents/skills/engines-agents-style-check
python -m scripts.check_engines_agents_style
```

两个检查器只覆盖能机械化判断的部分。通过不等于整份风格合规。
