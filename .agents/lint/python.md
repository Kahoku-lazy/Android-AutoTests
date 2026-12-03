# Python 与测试

三条都阻塞，也都在 CI 的 python job 里。

| 门禁 | 查什么 | 范围 | 实现 |
|---|---|---|---|
| ruff-format | 格式 | 平台五个目录 + `tests/` | `ruff format --check` |
| ruff-lint | 已选规则 | 同上 | `ruff check` |
| pytest-collect | 测试能不能收集 | `tests/pytest.ini` 纳入的用例 | `pytest --collect-only -q` |

平台五个目录见 [backend.md](backend.md)。`ruff.toml` 另外排除 `**/migrations/*`、缓存、虚拟环境和两处 vendored skill。

`ruff-lint` 当前启用的是：import 排序、未使用、未定义、裸 `except`、`print`、引号、SQL 字符串拼接。

`pytest-collect` 不执行用例。要真跑测试，用 `python -m pytest -c tests/pytest.ini`。

引擎自己的两道 ruff 见 [engines.md](engines.md)。
