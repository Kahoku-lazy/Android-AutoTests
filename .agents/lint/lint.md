# lint 目录

这里只登记**已经在执行**的检查。真相源是 `utils/check_gates.py` 的 `build_gates()`。

```text
python -m run check
```

本地 **2** 条，均为阻塞项：

| 门禁 | 查什么 | 实现 |
|---|---|---|
| `module-responsibility` | 模块单一职责：跨 App 写库、跨 App 内部实现 import、引擎能力泄露，以及模块允许依赖清单与 16 条禁止合同 | `utils.gen_arch_stats --check-boundaries` + `utils.linting`（配置在仓库根 `.linting`） |
| `secrets-leak` | 明文密钥与业务数据泄露：硬编码密码 / API Key / Secret / 默认密码、前端凭据，以及受管业务目录厂商标识与禁用资产路径 | `utils/check_gates.py` 的 `secrets_leak_gate()` + `business_asset_gate()` |

详细口径：

- [boundaries.md](boundaries.md)：`module-responsibility` 的两部分（boundary + linting）
- [credentials.md](credentials.md)：`secrets-leak` 的凭据与业务资产扫描

其余门禁均已删除，不再执行。

## 配置留在原地

| 文件 | 谁读 |
|---|---|
| `.linting`、`utils/linting/` | `module-responsibility` 的依赖清单/合同部分 |
| `utils/boundary-whitelist.json` | `module-responsibility` 的 boundary 白名单（当前不存在，按空列表） |
| `utils/check_gates.py` | 两条门禁注册表与 `secrets-leak` 实现 |
| `.github/workflows/ci-phase1.yml` | CI |

## 改一条检查

1. 依赖方向改仓库根 `.linting`，不改 `utils/linting/`。验收见 [boundaries.md](boundaries.md)。
2. 凭据/业务资产扫描规则改 `utils/check_gates.py` 的 `secrets_leak_gate()`。
3. 改完跑 `python -m utils.check_gates`；只跑一条用 `--only module-responsibility` 或 `--only secrets-leak`。
