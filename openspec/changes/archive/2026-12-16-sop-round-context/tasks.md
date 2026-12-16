## 1. 上下文隔离

- [x] 1.1 在 `engines/ae_harness/workflow/sop/runner.py` 的 `build_sop` 增加可选 `step_roles` 参数，并在 `run_sop` 增加可选 `step_roles_factory`，按步骤索引(1 起)调用工厂并支持 awaitable；不传工厂时行为不变。
- [x] 1.2 在 `engines/backend_bridge/workflow/bound_sop.py` 构造基于 `build_bound_roles(observer=roles.observer)` 的异步工厂并传给 `run_sop`；验证：临时脚本断言 3 步流程使用 3 对不同 Agent 实例且重试复用同一步实例。

## 2. 工具结果与重复坐标

- [x] 2.1 新增 `engines/ae_harness/tools/adb/ledger.py` 实现任务级重复动作台账；在 `core.lock_serial` 中重置。验证：临时脚本断言同坐标第二次记录带 `repeat_count=2` 与坐标警告，重新 lock 后清空。
- [x] 2.2 在 `engines/ae_harness/tools/adb/tools.py` 给 tap/swipe/long_press 接入台账字段；给 tap/swipe/long_press/press_key 增加可选 `with_screen` 并返回动作后截图；在 `build_adb_tools`/`build_adb_readonly_tools` 注册前统一包装结果（追加 `cost_ms`、删除冗余字段）。验证：临时脚本与 `tests/arch/unit/test_app_start_ready_contract.py` 通过，工具数量保持 16/15。

## 3. 验证与门禁

- [x] 3.1 运行 `python -m pytest -c tests/pytest.ini tests/arch/unit/test_app_start_ready_contract.py tests/arch/unit/test_sop_report_contract.py tests/arch/unit/test_adb_keyboard_parity.py -q`，以及 `python -m ruff check` / `ruff format --check` 改动文件、engines 风格与 docstring 检查、`python -m utils.gen_arch_stats.py --check-boundaries`、`python -m run check`；如实记录结果。
