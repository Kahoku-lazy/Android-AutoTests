## Context

平台已把串口日志落盘为 `logs/serial_logs/{SKU}_{端口}.log`（RotatingFileHandler，10MB × 3 备份，行格式 `时间 - 记录器名 - 等级 - 消息`，行首时间固定 23 字节 `YYYY-MM-DD HH:MM:SS,mmm`，单行上限 4096 字节）。代码中已没有任何 AI 日志读取工具（`read_device_log` / `check_device_log` 随 `engines/agents` 于 2026-11-17 退役），同名规格仍在 `openspec/specs/device-log-read-tool/` 挂账。

实测（`H6810_7005`）：4 个文件 324998 行 / 35MB，全量解码 + 正则扫一遍 0.665s；其中 36681 行是同一条 3 秒心跳。覆盖窗口 `2026-10-26 03:25:36 ~ 2026-11-11 11:31:05`（约 16 天）。行为契约见 `specs/serial-log-search-tool/spec.md`。

## Goals / Non-Goals

**Goals:**

- 模型只需给 SKU / 端口、时间区间、正则，就能拿到少量命中内容或统计；输出有硬上限。
- 时间写法覆盖现场口语（`2026/11/10`、`16:34:05`、`-2h`），解析失败不猜。
- 查询受限的保留窗口时如实报告 `no_coverage` 与实际覆盖范围。
- 不触碰引擎依赖红线（`ae_harness` 不 import 底座、`engines` 不 import django、`uart_log` 不反向依赖上层）。

**Non-Goals:**

- 不改日志写入器、不按天切分文件、不调轮转保留参数（另立变更）。
- 不装配任务规划 / 执行 / 验收角色。
- 不新增 HTTP 接口页、不改前端。
- 不做全文索引或跨进程缓存。

## Decisions

### D1 检索核心在 `engines/uart_log/query.py`，工具层只做信封；经注入的 port 取能力

- 文件族定位（`{SKU}_{端口}.log` 及 `.1/.2/.3` 备份）、覆盖探测（首/末行时间各读 4KB）、字节二分、正则扫描、三种模式、限制全部落在 `engines/uart_log/query.py`，纯函数、不碰 django。
- `engines/ae_harness/tools/serial_log/tools.py` 只定义 `SerialLogPort` Protocol 与两个 `FunctionTool`（参数归一 + JSON 信封），不 import `engines.uart_log`。能力经 `_LogPort` 注入，沿用 `DevicePort`（`device_pool/tools.py`）与 `_DevicePort`（`ai_assistant/services/assistant_threads.py:364`）的既有模式。
- `_LogPort`（backend）负责两件事：`serial_log.api` 只读取端口 / SKU / 开关；调 `uart_log.query` 做检索。
- 备选：工具直接 import `engines.uart_log.query` —— 会被拒，因为 `ae_harness` 现状对 `engines.device/uart_log/vision` 的 import 为零，是一条要保持的边界。
- 备选：整块放 `ae_harness/tools/serial_log/` —— 会把文件格式知识从写入方（`uart_log`）复制一份，改格式要改两处，不取。

### D2 挂载只走技能勾选，不进「工具域」下拉

- 新增技能 `engines/backend_bridge/skills/platform/serial-log-analysis/SKILL.md`（category platform，`tools: [{domain: serial_log, preset: all}]`），在 `skill_tools._DOMAINS` 注册 `serial_log`。新建/编辑助手时在既有 `AssistantSkillsPicker` 里勾选即生效，前端零改动。
- `skill_tools._DOMAINS["serial_log"]`：`all` 与 `readonly` 都返回同一组只读工具（两个工具本身均只读），使技能按 `all` 或 `readonly` 声明都能通过 `skills/registry.py` 的预设校验。
- 不进 `ae_harness/tools/catalog.py` 与 `tool_selection.py`：`AssistantEditor.vue:271` 的「工具域」下拉吃 `list_tool_catalog()`，而 `card_agent.py:55` 调 `select_tools(tools)` 默认 `kind="ui_automation"`、`tool_selection.py:34` 限定 `{"adb"}`——下拉里现在选用例库/文档也会被静默过滤。再加一个只会多一个死选项；修那条是另一个变更。
- 形状：`build_skill_tools(chosen, device_port, log_port=None)`；`card_agent.build_card_agent(..., log_port=None)` 与 `thread_run.thread_agent(..., log_port=None)` 透传；`assistant_threads._turn` 传 `log_port=_LogPort(user_id)`。

### D3 时间轴只用落盘时间；固定格式字符串比较 + 字节二分

- 行首 23 字节固定宽度，同一格式下字典序即时间序；解析入参时间统一成 `YYYY-MM-DD HH:MM:SS,mmm` 字符串比较，不逐行 `strptime`。
- 候选文件：先读各文件首/末行时间，只打开与区间相交的；区间起点用字节偏移二分定位（取 mid 后第一条完整行的时间比较），约 log2(文件大小/4KB) ≈ 12 次 4KB 读；扫描到 `line[:23] > end` 即停。
- 反向场景（`end` 空、要最近一条）从文件尾部按块倒读，够数即停。
- 设备自报时间（消息体内的 `[2026-10-13 16:34:05]`）不参与匹配（裁决 Q1），避免两套时钟。
- 备选：每次全量顺序扫（实测 0.67s 可接受）——可用但把成本绑在文件大小上；保留二分为低成本优化，不引入索引存储。

### D4 输出闸门优先于扫描优化

- `lines`：命中缓冲上限 `limit`（≤200），列表倒序；同毫秒同来源合并（沿用旧 `device-log-read-tool` 口径）。达上限即停并标 `truncated`。
- `count`：不存原文，只累计总数、首末命中时间、按区间长度选分钟/小时/天分桶。
- `stats`：行文本归一化（数字、`0x…`、时间戳、`[x]` 级别标签等替换占位符）后计数取 Top N + 每条样本 —— 直接解决 99.9% 心跳噪声（实测会被聚成 1 条 36681 次）。
- `exclude` 正则先于 `pattern` 判定，命中排除行不计命中不出原文。
- 跨天且无 `pattern` 的 `lines` 请求直接 `range_too_wide`；`max_scan_lines` 是兜底硬上限，超限截断并标记。
- 平台读取按打开时文件大小做快照，只认完整行，避免半行。

### D5 只读适配器：新增 `serial_log.api.list_port_specs()`，不调 `ensure_log_ports`

- 现有 `port_service.list_ports()` 会调 `api.ensure_log_ports(...)` 写库，还给 `listening` 状态；只读工具不能触发写库与 reconcile。
- 新增只读口：`api.list_port_specs()` 返回 `[{port, sku, origin, enabled}]`（合并配置源与 `sl_log_ports` 现存行，绝不 CREATE/UPDATE）。文件候选路径用 `utils.logs.capture_file_path(sku, port)` 拼出。
- `no_coverage` 的覆盖窗口由 `query` 对候选文件探测得出，不读 DB。

### D6 结论码信封，不新增异常类

- 工具返回 `{status, conclusion, sku, ports, range, coverage, scanned, matched, returned, hits, note}`；失败一律 `status=false` + `conclusion` + 可读 `note`。
- 不新增自定义异常类（`engines/` 红线立项要求）；正则 / 时间解析错误在 `query` 内转成结论码，不在工具层抛。

### D7 退役过期规格

- `device-log-read-tool` 的 11 条需求在 delta 里全部 `REMOVED`，新能力 `serial-log-search-tool` 承接有效口径（只读约束、结论码、`lines` 合并排序）。
- 已知不一致、不在本单范围：`backend/apps/task_list/log_history.py::keyword_catalog_text` 无调用方且文案引用已不存在的 `check_device_log`，可另行清理。

## 模块防火墙自检

- **跨 App import**：无新增跨 App 写路径。`assistant_threads.py` 通过 `serial_log.api`（读接口）取端口信息；不 import `serial_log` 的 service / views 内部实现。
- **写库收敛**：本次无任何写库动作；不新增表 / 字段 / 迁移。
- **engines 边界**：`ae_harness` 不 import 底座（经注入 `SerialLogPort`）；`engines` 不 import django / `apps.*`；`uart_log` 不反向依赖 `ae_harness` / `backend_bridge`；`backend` 可 import `engines`（既有方向）。
- **前端不直连数据库**；本单不改前端与仪表盘。
- **不新增自定义异常类**：结论码信封代替。
- **工具 docstring**：两个工具函数按规则写首行摘要 + `Args:`（交模型说明）。

## Risks / Trade-offs

- [模型用宽区间不加正则，一次拉几十万行] → `range_too_wide` 拒绝 + `max_scan_lines` + `limit` 截断并提示。
- [心跳噪声淹没真实日志] → `stats` 模式 + `exclude`；技能正文写明「先看模板频次再决定排除」。
- [轮转把区间劈成两段，模型误判中间断流] → 覆盖按文件拼接回显，`note` 标注跨轮转边界。
- [边写边读到半行] → 按打开时文件大小锁快照，只认完整行。
- [只给时刻但当天无数据] → 不回退到其它日期，直接 `no_coverage` + 可用窗口（避免模型把 11/10 的日志当成今天的）。
- [同 SKU 多端口结果混合混淆] → 每条命中带 `port`；可用 `port` 收窄。
- [文件被截断 / 轮转时二分定位失效] → 每次查询重新探测首末行时间，不做跨次缓存。

## Migration Plan

- 无数据迁移、无 DB 迁移、无 API 破坏。上线即生效：新建技能出现在 `GET /api/ai/skill-catalog/`，运营在助手配置里勾选。
- 回退：从 `skill_tools._DOMAINS` 去掉 `serial_log`、删除技能目录与 `log_port` 透传（或仅取消助手的技能勾选即可让工具不再挂载，代码可留在原地）。
