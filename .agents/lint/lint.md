# lint 目录

这里只登记**已经在执行**的检查。真相源是 `utils/check_gates.py` 的 `build_gates()`。

```text
python -m run check
```

本地 **34** 条。退出码只看阻塞项，当前 **33** 条阻塞、**1** 条告警。

CI 是 `.github/workflows/ci-phase1.yml`，只在推送 `Kahoku` 和指向它的 pull request 时跑。`python`、`frontend` 两个 job 共点名 **30** 条。

| 文件 | 内容 |
|---|---|
| [backend.md](backend.md) | Django、迁移、OpenAPI、静默异常、业务资产 |
| [python.md](python.md) | ruff、pytest 收集 |
| [engines.md](engines.md) | 引擎 ruff、退役、Agent 构造、风格告警 |
| [frontend.md](frontend.md) | ESLint、类型、格式、测试、构建、体积、假数据 |
| [frontend-style.md](frontend-style.md) | 样式、虚线、字体 |
| [credentials.md](credentials.md) | 硬编码凭据 |
| [boundaries.md](boundaries.md) | 跨 App 边界与模块依赖 |

## 不进 CI 的 4 条

| 门禁 | 原因 |
|---|---|
| `cred-default-pwd` | 命中也返回通过，只打印 |
| `inline-style` | 同上 |
| `engines-agents-style` | 告警。命令非 0 记 WARN，不改退出码 |
| `font-rules` | 会失败，但 CI 没点名。`npm run dev` / `npm run build` 的前置会跑它 |

`check-fonts` 不在这 34 条里。它挂在 `dev` / `build` 前置，失败会中止构建，说明见 [frontend-style.md](frontend-style.md)。

## 配置留在原地

工具只认自己的默认路径，不搬进本目录。

| 文件 | 谁读 |
|---|---|
| `ruff.toml` | ruff 四条 |
| `tests/pytest.ini` | pytest-collect |
| `frontend/eslint.config.js` | eslint |
| `frontend/.prettierrc`、`frontend/.prettierignore` | prettier、prettier-ts |
| `frontend/tsconfig.json` | vue-tsc |
| `frontend/vite.config.js` | vitest、vite-build |
| `frontend/bundle-budgets.json` | bundle-budget |
| `frontend/tests/check-style-gates.mjs`、`token-values.json` | style-gates |
| `frontend/tests/check-dashed-whitelist.mjs` | dashed-whitelist |
| `frontend/tests/check-font-rules.mjs`、`public/fonts/font-registry.json` | font-rules |
| `frontend/tests/check-fonts.mjs` | dev / build 前置 |
| `utils/check_gates.py` | 全部 34 条 |
| `.linting`、`utils/linting/` | linting |
| `utils/frontend-whitelist.json` | vue-file-size |
| `utils/boundary-whitelist.json` | boundary。当前不存在，按空列表 |
| `.github/workflows/ci-phase1.yml` | CI |

OpenSpec 的两份配置、`.gitattributes`、`.gitignore`、`dependabot.yml`、`frontend/.npmrc` 不参与这些检查。`npm run depcruise` 没接进注册表，也不算。

## 改一条检查

1. 依赖方向改仓库根 `.linting`，不改 `utils/linting/`。验收见 [boundaries.md](boundaries.md)。
2. 其它判定只改 `build_gates()`。
3. 新的阻塞项要进 CI，就把名字加进对应 job 的 `--only`。告警项不加。
4. 回到对应的模块文件改那一行。漏改不会让门禁失败，但目录会失真。
