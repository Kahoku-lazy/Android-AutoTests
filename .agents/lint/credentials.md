# 凭据

四条都是逐行正则，不做语法分析。前端那条在 [frontend.md](frontend.md)。

| 门禁 | 命中 | 范围 | 结果 |
|---|---|---|---|
| cred-password | `password = '...'` | 平台五个目录 + `engines/` | 阻塞，CI python |
| cred-apikey | `api_key` 被赋成 `'sk-...'` | 平台去掉 `backend/models/`，加 `engines/` | 阻塞，CI python |
| cred-secret | `secret_key` 或 `private_key` 被赋成字面量 | 同上 | 阻塞，CI python |
| cred-default-pwd | `'admin123'`、`'autotests2026'`、`'password'` | 平台去掉 `backend/models/` | 只打印，仅本地 |

排除：

- `cred-password` 放过空字符串，也放过行内含 `PASSWORD` 的行。
- `cred-secret` 放过行内含 `os.environ` 或 `getenv` 的行。
- `cred-default-pwd` 放过行内含 `PASSWORD`、`test`、`__pycache__` 的行。命中后仍返回通过，汇总恒为 PASS。

平台五个目录见 [backend.md](backend.md)。
