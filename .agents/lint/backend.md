# 后端

「平台」指这五个目录：

```text
backend/apps/  backend/config/  backend/gateway/  backend/shared/  backend/models/
```

六条都阻塞，也都在 CI 的 python job 里。

| 门禁 | 查什么 | 范围 | 实现 |
|---|---|---|---|
| django-check | Django 系统检查 | 当前 settings 装载的检查 | `python -m manage check` |
| makemigrations-check | 模型与迁移一致 | 全部已安装 App | `makemigrations --check --dry-run` |
| openapi-schema | 契约能生成、无警告，且与基线逐字一致 | spectacular 的全部输出 | 基线 `openspec/openapi.yaml`；临时件 `temps/openapi.generated.yaml` |
| openapi-coverage | 业务路径都已写进契约 | 以 `api/` 开头的路由 | `utils/check_openapi_coverage.py` |
| silent-except | 捕获后什么都不做 | 见下 | `check_gates.py` 的 AST |
| business-asset | 厂商标识与禁用路径 | 见下 | `check_gates.py` |

`openapi-coverage` 排除四条：`/api/ai/`、`/api/cases/`、`/api/schema/`、`/api/swagger/`。路径里带 `format` 的也不算。

`silent-except` 只报这一种写法：`except` 里只有 `pass`、`continue` 或 `break`，同时没有日志、没有 `raise`、也没有 `silent-except` 或 `noqa`。扫描根是仓库根下的 `apps/`、`config/`、`gateway/`、`shared/`、`engines/`，并跳过 `migrations`。前四个目录不存在，当前只有 `engines/` 真有代码被扫到。

`business-asset` 查两件事：

- `engines/agents/config/data/app_info/` 的文件名和正文不得出现 `govee`。
- 这两个路径不得重新出现：`engines/agents/config/data/app_info/govee_home.md`、`engines/ae_harness/workflow/sop/steps/govee_widget.yaml`。
