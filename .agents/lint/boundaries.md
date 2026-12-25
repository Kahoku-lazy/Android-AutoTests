# 模块边界

两部分合并在门禁 `module-responsibility` 里，阻塞，由 CI 的 python job 执行。

| 部分 | 查什么 | 实现 |
|---|---|---|
| boundary | 写库、五个内部模块名、`.u2` | `utils/gen_arch_stats.py --check-boundaries` |
| linting | 允许依赖 + 16 条禁止合同 | `python -m utils.linting`，读仓库根 `.linting` |

## boundary

只留 import 图表达不了的三件事：

1. 跨 App 写对方模型。只认 `objects.create`、`objects.update`、`filter().update()`、`filter().delete()`。对方 `api.py` 写自己的模型不报。
2. `from backend.apps.<app>.<模块> import` 不得指向 `service`、`runner`、`consumer`、`callbacks`、`state_machine`。本 App import 自己不报。
3. `backend/apps` 与 `backend/gateway` 的代码行不得出现 `.u2`。注释和字符串不算。

扫描跳过 `migrations`。`utils/boundary-whitelist.json` 当前不存在，按空列表处理。

## linting

配置是仓库根 `.linting`，纯数据、不带注释。执行器在 `utils/linting/`。

```text
只有登记过的模块才受约束。
每个模块只能 import 它 depends_on 里列出的模块。
```

当前 **20** 条 `[[modules]]`：13 个平台 App、6 个引擎包、1 个公共包 `utils`。`utils` 标了 `utility = true`，谁 import 它都不用登记。

| 模块 | 允许依赖 |
|---|---|
| accounts | ai_assistant |
| ai_assistant | device_pool、model_config、usage_ledger、ae_harness、backend_bridge |
| bug_manager | task_list |
| case_manager | 无 |
| dashboard | ai_assistant、case_manager、device_pool、model_config、task_list、usage_ledger |
| device_pool | engines.device |
| knowledge_search | model_config、usage_ledger、ae_harness |
| model_config | backend_bridge |
| ops_console | accounts、ai_assistant |
| report_generator | ai_assistant、task_list |
| serial_log | engines.device、uart_log |
| task_list | ai_assistant、bug_manager、case_manager、device_pool、usage_ledger、ae_harness、backend_bridge、engines.device |
| usage_ledger | backend_bridge |
| ae_harness、device、uart_log、vision、engines.utils | 无 |
| backend_bridge | ae_harness |
| utils | 公共包，不受清单约束 |

空清单表示不许 import 其它已登记模块。`exact = true`，清单里多写一条没用到的依赖也会失败。`backend/shared`、`backend/gateway`、`config`、`models` 没登记，import 它们不判。允许清单只看直接 import。

扫描根是仓库根，排除缓存、`migrations`、`tests/`、虚拟环境。

### 16 条红线

| 合同 | 谁 | 不许碰 |
|---|---|---|
| engines-purity | engines | django、backend.apps、旧包 apps |
| engine-base-direction | device、vision、uart_log | backend_bridge、ae_harness |
| ae-harness-isolation | ae_harness | 其它引擎包、根 utils |
| no-device-implementation-leak | backend.apps、backend.gateway | uiautomator2、engines.device.android |
| 12 条 `*-cross-app` | 除 model_config 外的每个 App | 其它 App 的内部模块 |

12 条只放行这些公开面：

| 合同 | 放行 |
|---|---|
| accounts | ai_assistant.api |
| ai_assistant | device_pool.api、usage_ledger.api |
| bug_manager | task_list.models、task_list.case_identity |
| case_manager、device_pool、serial_log、usage_ledger | 无 |
| dashboard | ai_assistant.models、case_manager.api、device_pool.models、task_list.api、task_list.models、usage_ledger.models、usage_ledger.rates |
| knowledge_search | usage_ledger.api |
| ops_console | accounts.api、ai_assistant.api |
| report_generator | ai_assistant.models、task_list.models、task_list.case_identity |
| task_list | ai_assistant.api、ai_assistant.models、bug_manager.api、case_manager.api、device_pool.api、usage_ledger.api、usage_ledger.pricing |

`model_config` 只有允许清单，没有自己的跨 App 红线。其它 12 条的禁止名单里也没有它。

`allow_indirect_imports = true` 表示**只查直接边**。12 条 App 合同和设备实现这条是这样。没写这个字段的三条（引擎纯度、底座方向、ae_harness 隔离）会查最短间接链。

`ignore_imports` 匹配不到真实 import 时，告警级别为 `error` 的合同退出码是 2。级别为 `none` 的不做这个检查。

不解析 `__import__` 和 `importlib`。外部包只认顶层名。没有行内豁免注释。`TYPE_CHECKING` 里的 import 默认不查。

### 怎么跑，怎么验收

```bash
python -m utils.linting
python -m utils.linting --json
python -m utils.check_gates --only module-responsibility
```

退出码：`0` 通过，`1` 有违规或多写的依赖，`2` 配置错误。

改完 `.linting` 后：

1. `python -m utils.linting` 应通过。
2. `--json` 里应有 16 条合同，且全部 `kept: true`。
3. 在 `temps/probe/` 造一条违规，确认退出码 1。内部包、外部包、白名单放行三种都要看过。
4. 把一条 `ignore_imports` 改成不存在的边，确认退出码 2。只对告警级别为 `error` 的合同成立。

这两个开关只用于审计，不写回配置，输出带 `[AUDIT]`：

```bash
python -m utils.linting --check-type-checking
python -m utils.linting --strict-indirect
```

`python -m utils.linting export --out-dir <目录>` 可生成 `tach.toml` 和 `.importlinter`。两个工具已经移出依赖，这条只作对照。

放宽或收紧依赖方向，按根 `AGENTS.md` 先提变更申请，批准后再改 `.linting`。
