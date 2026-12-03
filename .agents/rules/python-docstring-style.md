# 注释

全仓不写模块 docstring、类 docstring、普通函数 docstring，也不写函数体内的 `#` 注释。模块职责、字段枚举和调试入口写进 `.agents/docs/glossary/` 或对应 `AGENTS.md`。

只保留三类：

- `engines/ae_harness/tools/**` 里交给 `FunctionTool` 的函数，以及 `engines/ae_harness/knowledge/tool.py` 的 `search_knowledge`：首行一句话摘要加 `Args:`，每个参数一行。AgentScope 用它们做工具说明，删掉模型就看不到。
- `tests/**/e2e/**` 里 `test_*` 的 docstring。`tests/conftest.py` 拿它当报告标题。
- 工具链指令：`# noqa`、`# type: ignore`、`# pragma: no cover`、shebang、编码声明。`silent-except` 只写 `# silent-except`，不写解释。

```text
cd .agents/skills/engines-docstring-check
python -m scripts.docstrings check
python -m scripts.docstrings check --all
python -m scripts.docstrings read --changed
```

检查只要求工具函数的首行摘要和 `Args:` 覆盖参数。缺模块头不再报错。
