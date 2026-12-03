# tests 索引

> 层级：根 `AGENTS.md` → **本文件** → [tests.md](../.agents/rules/tests/module-rules/tests.md)
> 本文件是测试口径。用例和目录以 `tests/` 代码为准；口径冲突时以本文件为准。

`tests/` 只做功能级灰盒、浏览器 b2b、落库校验、页面加载性能预算。单元测试不进这里：写代码时就地跑，脚本放 `temps/`，不提交、不进 CI。

## 测试口径（红线）

1. **只收四类**：功能灰盒（`tests/<模块>/api/`、`tests/<模块>/integration/`）、浏览器 b2b（`tests/<模块>/e2e/`）、落库校验（写在灰盒用例末尾，不单独建目录）、页面加载性能预算（`tests/perf/`，只收 `perf` marker，未设置 `PERF_RUN=1` / `PERF_BASE_URL` 时一律跳过）。
2. **禁止新增单元测试**：`tests/<模块>/unit/` 已整体迁出（2026-11-24），不得再建。按函数 / 分支 / 边界值写的用例一律不进 `tests/`。
3. **颗粒度 = 功能**：一个功能一条用例，断言"调用方或用户能观察到的结果"。禁止把同一个功能拆成多条按函数或按分支的用例，对照见下节。
4. **落库校验并入灰盒**：写类功能必须在同一条用例末尾用 ORM 读回，断言"前端改过的数据确实进了库"；不另建 `db/` 层。
5. **唯一例外：`tests/arch/unit/` 契约守护** —— 零 I/O、只读源码断言前后端两侧一致（API 路径、鉴权姿态、表单校验、响应形状）。它不测业务函数实现，不受第 2 条约束；新增只允许这一类"一致性守护"。

## 一条用例怎么写

| 类型 | 落位 | 一条用例长什么样 |
|---|---|---|
| 灰盒 | `tests/<模块>/api/` 或 `integration/` | 走完功能链路（登录 → 建 → 查 → 删），断言状态和关键字段；写操作末尾 ORM 查库 |
| 浏览器 b2b | `tests/<模块>/e2e/` | Playwright 点真实页面，断言用户看得见的提示、弹窗或列表变化 |
| 落库校验 | 灰盒用例末尾 | 写操作之后 ORM 读回该行，断言字段已变 |
| 契约守护 | `tests/arch/unit/` | 读源码或路由表做一致性断言，不启服务、不连库 |
| 页面加载性能 | `tests/perf/` | 冷缓存跑 N 轮，中位数对照 `budgets.json`；空壳页（`renderedChars == 0`）判失败 |

颗粒度对照：

- 要这样写：`test_platform_assistant_create_and_delete`，新建 → 列表可见 → 删除 → 列表消失 → 库里无残留。
- 不要按函数拆：`test_create_serializer_validate`、`test_delete_view_status_code`、`test_model_str`。
- 不要按分支拆：`test_login_empty_password`、`test_login_too_long`。这些分支本身就是需求点名的功能时除外。

单元断言若要长期守住，改写成灰盒用例或契约守护，不要留在 `temps/` 当资产。存量已迁到 `temps/tests-unit-archive/`；`pytest.ini` 的 `norecursedirs = temps` 让它们不被收集。回退：`git checkout 41dbdc71 -- tests/<模块>/unit tests/engines`。

## 性能预算

1. 阈值在 `tests/perf/budgets.json`：`dev`（5173，未打包）和 `preview`（4173，生产构建）两档，字段是 `lcp_ms` / `load_ms` / `transfer_kb` / `requests`。`basis` 记为什么是这个数，`baseline` 记当次中位数。
2. 默认不跑。开启：`PERF_RUN=1 python -m pytest -c tests/pytest.ini -m perf`，前端要已启动。收尾若被 `[/login]` 弄崩，加 `-p no:deepeval`。
3. 生产口径：`$env:PERF_BASE_URL="http://localhost:4173"; $env:PERF_PROFILE="preview"`。先 `npx vite build`，再 `npx vite preview --port 4173`。
4. 明细写到 `tests/reports/perf/page-load-*.json`，不入库。
5. 调整阈值必须写清依据（哪台机、什么构建、几轮中位数）。不许为了变绿而放宽。
6. `transfer_kb` 按「含 24.1MB 本地中文字体」标定（`requires_fonts: true`）。字体不入库；缺失时带原因 skip，不许把大约 2MB 的传输当通过。补齐方式见 `budgets.json` 的 `fonts_note`。

## 代码规范

1. 用例文件名必须以 `test_` 开头。
2. 测试报告只进 `tests/reports/`。仓库根目录不建 `reports/`。

## 怎么用

1. 先读上面的口径和代码规范。
2. 再读 [tests.md](../.agents/rules/tests/module-rules/tests.md)，那里只记代码里看不出的跨层边界。
3. 用例放哪、现在覆盖了什么，直接看 `tests/`。跨层改动先看红线第 5 条。
