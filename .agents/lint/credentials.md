# 明文密钥与业务数据泄露

门禁 `secrets-leak` 一条，阻塞，CI 的 python job 执行。实现见 `utils/check_gates.py` 的 `secrets_leak_gate()`，命中任一规则即失败。

## 凭据扫描

逐行正则，不做语法分析。

| 子规则 | 命中 | 范围 |
|---|---|---|
| cred-password | `password = '...'` | 平台五个目录 + `engines/` |
| cred-apikey | `api_key` 被赋成 `'sk-...'` | 平台去掉 `backend/models/`，加 `engines/` |
| cred-secret | `secret_key` 或 `private_key` 被赋成字面量 | 同上 |
| cred-default-pwd | `'admin123'`、`'autotests2026'`、`'password'` | 平台去掉 `backend/models/` |
| cred-frontend | `api_key` / `password` / `token` / `secret` 被赋长度 ≥ 8 的字面量 | `frontend/src` 的 `.js` / `.vue` / `.ts` |

排除：

- `cred-password` 放过行内含 `PASSWORD` 的行。
- `cred-secret` 放过行内含 `os.environ` 或 `getenv` 的行。
- `cred-default-pwd` 放过行内含 `PASSWORD`、`test`、`__pycache__` 的行。
- `cred-frontend` 跳过含 `node_modules`、`.test.` 的行，以及 key 前紧跟 `:`、`.`、`-` 的赋值行。

平台五个目录见 [boundaries.md](boundaries.md)。

## 业务数据泄露

`business-asset` 是 `secrets-leak` 的子检查：

- `engines/agents/config/data/app_info/` 下文件名或正文出现受限厂商标识 `govee` 即失败。
- 两个禁用资产路径不得重新出现：`engines/agents/config/data/app_info/govee_home.md`、`engines/ae_harness/workflow/sop/steps/govee_widget.yaml`。
