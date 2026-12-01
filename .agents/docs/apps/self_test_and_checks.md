# 后端自测与检测指令速查

> 位置：`.agents/docs/apps/self_test_and_checks.md`（2026-11-23 由 `backend/apps/自测与检测指令.md` 迁入）
> 仓库根目录执行。覆盖：Django 框架自检、单元/集成测试、代码风格、类型检查、本仓库 Django 相关规范检测。
> 配置来源：`ruff.toml`、`tests/pytest.ini`、`backend/AGENTS.md` §1、CI `.github/workflows/ci-phase1.yml`
> 关单门禁（逐项量规）→ `backend/AGENTS.md` §3 + [`.agents/lint/lint.md`](../../lint/lint.md)（33 条门禁登记表）

---

## 0. 日常最小组合（改完 apps 后）

```bash
python manage.py check
python manage.py makemigrations --check
ruff check backend/apps/ backend/config/ backend/gateway/ backend/shared/ backend/models/
ruff format --check backend/apps/ backend/config/ backend/gateway/ backend/shared/ backend/models/
python -m pytest -c tests/pytest.ini -m "api or integration"
```

涉及 HTTP/鉴权时再加：`python -m pytest -c tests/pytest.ini -m api`  
只改某一个 app：`python -m pytest -c tests/pytest.ini tests/<模块>/` 或 `python -m pytest -c tests/pytest.ini -m device_pool`

> **单元测试不在 `tests/` 里**：`tests/<模块>/unit/` 已于 2026-11-24 整体迁出，口径见 [`tests/AGENTS.md`](../../../tests/AGENTS.md)。
> `-m unit` 现在只指向 `tests/arch/unit/` 的契约守护，别拿它当"纯逻辑单测"用。

---

## 1. Django 框架自检（system check）

| 指令 | 作用 |
|------|------|
| `python manage.py check` | 全项目系统检查（配置/模型/URL/模板等） |
| `python manage.py check <app_label>` | 只查某个 app，如 `case_manager` |
| `python manage.py check --deploy` | 部署项（SECRET_KEY、DEBUG、HTTPS 等）；本地可参考，CI 不阻断 |
| `python manage.py check --tag models` | 按标签只跑一类 |
| `python manage.py check --tag urls` | URL 相关 |
| `python manage.py check --tag security` | 安全相关 |
| `python manage.py check --list-tags` | 列出可用标签 |
| `python manage.py check --fail-level WARNING` | 警告也当失败 |

常见标签：`admin` `caches` `commands` `compatibility` `database` `files` `models` `security` `staticfiles` `templates` `translation` `urls`

扩展点（自定义检查）：`django.core.checks` + `@register()`，在 `AppConfig.ready()` 中加载。

---

## 2. 迁移自检（Django）

| 指令 | 作用 |
|------|------|
| `python manage.py makemigrations --check` | 模型有变更却未写 migration → 非 0 退出（不写文件） |
| `python manage.py makemigrations --dry-run` | 只预览会生成什么 |
| `python manage.py showmigrations` | 查看迁移应用状态 |
| `python manage.py makemigrations <app>` | 为指定 app 生成迁移 |
| `python manage.py migrate` | 应用迁移 |

---

## 3. 单元测试 / 集成测试

### 3.1 本仓库推荐：pytest（`tests/pytest.ini`）

> 配置在 `tests/pytest.ini`；在仓库根目录执行时命令需带 `-c tests/pytest.ini`（或显式传测试路径，pytest 会自动发现该配置）。

```bash
python -m pytest -c tests/pytest.ini                    # tests/ 下全部
python -m pytest -c tests/pytest.ini -m api             # 灰盒（接口）：HTTP + 鉴权
python -m pytest -c tests/pytest.ini -m integration     # 灰盒（服务层）：ORM / 多模块
python -m pytest -c tests/pytest.ini -m "api or integration"   # 日常后端自测
python -m pytest -c tests/pytest.ini -m e2e             # 浏览器 b2b（慢）
python -m pytest -c tests/pytest.ini -m perf            # 页面加载性能预算（需 PERF_RUN=1）
python -m pytest -c tests/pytest.ini -m arch            # 架构契约
python -m pytest -c tests/pytest.ini -m unit            # 只给 tests/arch/unit 的契约守护
python -m pytest -c tests/pytest.ini -m auth            # 按业务模块（当前只有 auth / device_pool 在用）
python -m pytest -c tests/pytest.ini tests/<模块>/api -v
python -m pytest -c tests/pytest.ini tests/auth/api/test_login_page.py -k test_create
```

层级 marker：`api` | `integration` | `e2e` | `perf` | `arch` | `unit`（仅 `tests/arch/unit`）| `slow`  
业务 marker：`pytest.ini` 注册了 `auth` `device_pool` `device_inspector` `element_locator` `case_manager` `dashboard` `report_generator` `ai_assistant`，
但**当前只有 `auth` 与 `device_pool` 有用例标记**；其余 6 个注册着却 0 用例，`-m <它们>` 会筛出空集。  
`pytest.ini` 里**没有** `ui` marker，别再写 `-m ui`。

设置模块：`DJANGO_SETTINGS_MODULE = tests.test_settings`

### 3.2 Django 原生（unittest）

```bash
python manage.py test
python manage.py test apps.case_manager
python manage.py test apps.case_manager.tests --keepdb
python manage.py test --failfast
python manage.py test --parallel
```

层级靠基类，**没有**官方 `--unit` / `--integration` 开关：

| 基类 | 更接近 |
|------|--------|
| `SimpleTestCase` | 单元（不碰 DB） |
| `TestCase` | 集成（DB，事务回滚） |
| `TransactionTestCase` | 更重集成 |
| `LiveServerTestCase` | 接近 E2E |
| `Client` / `APIClient` | 视图 / DRF 接口集成 |

本仓库日常以后端 **pytest** 为准。

---

## 4. 代码风格与规范检测（ruff；规则见 `ruff.toml` 与 `backend/AGENTS.md` §1）

配置：仓库根目录 `ruff.toml`（line-length=100，py313）。

```bash
# 检查（与 CI 路径一致）
ruff check backend/apps/ backend/config/ backend/gateway/ backend/shared/ backend/models/
ruff format --check backend/apps/ backend/config/ backend/gateway/ backend/shared/ backend/models/

# 自动修复
ruff check --fix backend/apps/ backend/config/ backend/gateway/ backend/shared/ backend/models/
ruff format backend/apps/ backend/config/ backend/gateway/ backend/shared/ backend/models/
```

| 规则族 | 含义（规范出处） |
|--------|------------------|
| `I` | Import 顺序：stdlib → 第三方 → 项目（§3） |
| `F401` | 禁止未使用 import（§3） |
| `F403` / `F405` | 禁止 `from x import *`（§3） |
| `E722` | 禁止裸 `except:`（§8） |
| `T201` | 禁止 `print()`，用 logging（§11；management/commands、tools、tests 豁免） |
| `Q` | 双引号（§11） |

排除：`**/migrations/*`、`**/__pycache__/*` 等。

---

## 5. 类型检查（可选，Django 相关）

```bash
# basedpyright（与 Cursor 诊断同源，推荐；根目录 mypy.ini 已移除，不再维护 mypy 配置）
pip install basedpyright
basedpyright backend/apps/accounts backend/apps/ backend/shared/
basedpyright backend/apps/          # 全量
```

---

## 6. 本仓库 Django 相关规范 / 架构检测

```bash
# 架构文档是否落后代码
python -m utils.gen_arch_stats --check-md --doc <架构文档路径>

# 跨模块 ORM 写 / 防火墙边界（apps 间）
python -m utils.gen_arch_stats --check-boundaries

# 前端相关架构检查
python -m utils.gen_arch_stats --check-frontend
```

模块防火墙要点（详见 [`backend/AGENTS.md` §1.2](../../../backend/AGENTS.md) + [`.agents/lint/linting.md`](../../lint/linting.md) 第 3 节）：

- 允许：跨 App 读 Model；跨 App 调对方 `api.py`
- 禁止：跨 App 写 ORM；跨 App import service/runner/consumer/state_machine

---

## 7. 分层对照（改代码时选哪层）

| 层 | 指令 | 查什么 |
|----|------|--------|
| 框架 | `manage.py check` (+ `--deploy`) | Django 配置/模型/URL/安全 |
| 迁移 | `makemigrations --check` | 漏 migration |
| 风格 | `ruff check` / `ruff format --check` | 写法与格式规范 |
| 类型 | `mypy` / `basedpyright` | 类型与 Django stubs |
| 单元 | —— | 不进 `tests/`；就地跑一次放 `temps/` |
| 契约守护 | `python -m pytest -c tests/pytest.ini -m unit` | `tests/arch/unit` 只读源码的一致性断言 |
| 集成 | `python -m pytest -c tests/pytest.ini -m integration` / `api` | ORM、HTTP、模块协作 |
| 边界 | `python -m utils.gen_arch_stats --check-boundaries` | backend/apps 防火墙 |
| E2E | `python -m pytest -c tests/pytest.ini -m e2e` | 真链路（不全量日常跑） |

---

## 8. PowerShell 一键（可选复制）

在仓库根目录：

```powershell
python manage.py check
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python manage.py makemigrations --check
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
ruff check backend/apps/ backend/config/ backend/gateway/ backend/shared/ backend/models/
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
ruff format --check backend/apps/ backend/config/ backend/gateway/ backend/shared/ backend/models/
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -m pytest -c tests/pytest.ini -m "api or integration"
```
