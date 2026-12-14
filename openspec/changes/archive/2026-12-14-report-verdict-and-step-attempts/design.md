## Context

动机与用户可见问题见 `proposal.md`，取证细节见 `temps/report-verdict-retry-forensics.md`。方案需要的现状约束：

- 报告文档由 `engines/ae_harness/event/report_model.py` 单一入口构建：SOP 走 `build_aligned_report()`（由 `AlignedRun.end()` 调用），单角色/目标/团队走 `build_run_report()`（由 `write_run_document()` 调用）。
- SOP 步骤结论（`passed` / `attempts`）已经在跑完时写进对齐记录的 `steps[]`；每次尝试的官方事件（`SOP_STEP_STARTED.attempt`）也全量落在记录的 `events[]` 里。
- 当前分组归属靠 `AlignedRun.bind_step_reply()` 按「第几次 STARTED」计数分配，模型层再按 `reply_ids` 反查步骤名，查不到时解析正文 `### 目标：`。
- 目标编排的结论（`pass` / `fail` / `impossible`）在 `run_goal()` 运行时就能拿到；团队编排的结论要等 `run_team_breakdown()` 解析队长回复后才成立，而 `run_team()` 已经先写了报告。
- 报告台账的行来自任务表（只读），现有 `status` 字段就是任务终态；台账禁止扫磁盘。

## Goals / Non-Goals

**Goals:**

- 报告结论与任务结论同源，四类运行各走一条明确判据，没有「两套结论」的余地。
- 重试与未执行在报告页一眼可见，且分组数与 SOP 步骤数恒等。
- 台账能直接看到每份报告的结论，且与报告文档结论一致。
- 历史报告可离线重建，重建前后可对比。

**Non-Goals:**

- 不改 `summary.failed` 字段语义（仍是工具失败次数），避免影响已有消费方与既有规格表述。
- 不改任务结论本身（`all(passed)` 口径保留）；任务 `reason` 里「未执行步骤拼出空原因」的文案问题留到任务模块单独处理。
- 不改变 `agent-report/1` schema 版本，不新增接口路径。
- 不为历史报告做自动回溯改写；重建是显式的运维动作。

## Decisions

### 1. 结论判据收敛到一个函数，按运行形态取值

`report_model.py` 新增 `resolve_verdict(document, injected=None)`，优先级：

1. `run["运行中断"]` 非空 → FAIL，`verdict` 为「运行中断：原因」。
2. 文档有步骤段 → `all(checks[].passed)`；任一未通过即 FAIL，`verdict` 为「未通过 N 步」并点名步骤。
3. 调用方注入了运行结论（目标/团队）→ 用注入的 `ok` / `verdict` / `message`。
4. 以上都没有 → 沿用工具异常计数（`failed == 0`）。

*为什么不把任务状态写进报告*：报告文档要能单文件复现（`ae-harness-sop-report` 的既有要求），读 DB 会让报告依赖平台状态；也会让同一份文档在不同机器上渲染出不同结论。

*为什么不把目标/团队也塞进步骤段*：它们没有逐步验收记录，硬造步骤会把「子目标分组」变成与 SOP 同名不同义的东西。

### 2. 目标/团队结论通过「构建时注入」进报告，不改写已落盘文件

- `build_run_report(record, *, media_dir, verdict: dict | None = None)`、`write_run_document(record, html_path=None, verdict=None)` 各加一个可选参数。
- `run_goal()` 在流式循环里已经捕获结构化结论，收尾时把它转成 `{"ok", "verdict", "message"}` 传给 `write_run_document`。
- `run_team()` 新增可选回调 `verdict_of: Callable[[str], dict]`，在写报告前用队长回复算出结论；`bound_team` 注入 `run_team_breakdown`。未注入时保持原行为（不破坏其它调用方）。

*备选 A：先写报告再改 `meta`* → 两次落盘，中间态可能被读到，且容易与后续字段漂移。
*备选 B：把 `run_team_breakdown` 挪进 `ae_harness`* → 违反依赖方向（`backend_bridge` 才是平台落点）。

### 3. 步骤归属改用事件流推导，删掉文本兜底

新增 `resolve_step_of(document)`：扫描 `events[]`，维护 `current=(步骤序号, attempt)`，遇到 `SOP_STEP_STARTED` 就按「步骤名 → 声明顺序」切段；带 `reply_id` 的事件首次出现时绑定到 `current`。步骤名到序号的映射取自 `document["steps"][]` 的顺序（SOP 声明顺序）。

兜底顺序：事件流 → `steps[].reply_ids`（老文档）→ 整段归入第一个步骤；**不再解析 `### 目标：`**，查不到就维持当前分组，MUST NOT 造出 SOP 里没有的组名。

*为什么不用 `record.steps[].sop_attempt`*：它只在运行期存在、不落盘，无法用于历史重建；事件流两类文档都有，一份实现覆盖新旧。

### 4. 三个状态字段，未执行与失败分开

`checks[]` 每项增 `passed` / `attempts` / `message` / `state`；`phases[]` 增 `attempt` / `passed` / `state`。`state` 取值：

- `attempts == 0` → `unrun`（从未开始）
- `attempts > 0` 且 `passed` → `passed`
- 其余 → `failed`

`summary.failed` 保持工具失败次数；前端「失败」卡改为数 `checks[].state === "failed"` 的条数，没有 `checks` 时回落到 `summary.failed`。这样既不破坏文档字段语义，也消除「失败任务显示 0」。

### 4b. 分组内按尝试分块，尝试序号由文档下发

现状是「一个步骤的 3 次尝试会平铺成 6 个角色块」，展开后看不出第 1/2/3 次的边界，观感上等于把整步的所有动作堆在同一个章节里。修正：`phases[].blocks[]` 增 `attempt`，构建时按「尝试序号 → 角色 → agent」三级切块；前端在分组内先按 `attempt` 分组，尝试次数 > 1 时渲染「第 N 次」块头，再渲染角色块；次数为 1 时不渲染该层。

*为什么由文档下发而不是前端用 `steps[].sop_attempt` 反推*：一个角色块里可能先出现文本/思考、后面才有工具调用，前端反推要先扫到第一个工具卡才能判断归属，还会把没有工具调用的尝试块丢掉；文档构建时本来就知道回复属于哪一次尝试，直接写进块更准，也满足「文档是唯一数据源」。

*为什么切块不合并*：`_blocks()` 现在只按 (role, agent) 判断连续性，重试会让同一角色块跨越多次尝试；改成 (attempt, role, agent) 后，同一尝试内的角色块仍保持原有顺序，跨尝试自然断开。


### 5. 台账结论取任务结果，不读磁盘

`report_inventory._sop_item()` 增 `verdict`：`payload.status == "success"` → `pass`，否则 `fail`；智能体行不给该字段。前端 `结论` 列按「语义色 + 文字」渲染，`verdict` 缺失（智能体行/旧行）显示「—」。

*备选：逐行读 `*.report.json` 的 `meta.ok`* → 最多 500 行 × 文件读，违反台账的性能与「不扫磁盘」约束。

### 6. 历史重建是显式运维脚本，默认干跑

新增 `utils/rebuild_reports.py`（`python -m utils.rebuild_reports --run <run>|--all [--apply]`）：用 `build_aligned_report(aligned_json, media_dir)` 重算 `.report.json`；默认只打印「分组数、结论、字段差异」，`--apply` 才写盘，写前把原件备份到 `temps/report-backup/<run>/`。缺 `aligned.json` 或 `source != aligned` 的跳过并计数。

*为什么不放进接口*：重建是一次性数据修复，不该成为长期攻击面。

### 7. 目标/团队链路不再写 HTML 报告

`run_goal` / `run_team` 去掉 `HtmlReportRenderer().save(record)`，与「MUST NOT 再产出 `*.html` 报告」的现行规格对齐；`HtmlReportRenderer` 类本身保留给手工命令行入口。`engines/ae_harness/event/render*.py` 文件不删，只把 arch 契约测试从「文件必须不存在」改为「报告链路不得调用渲染器」。

## 模块防火墙自检

- `engines/` 仍不 import `apps.*` / `django.*`；团队结论由 `backend_bridge` 注入回调，依赖方向仍是 `backend → backend_bridge → ae_harness`。
- 后端只读 `Task` Model 派生 `verdict`，不写库、不跨 App import 内部实现；台账接口仍是只读。
- 前端不直连数据库；结论列只渲染接口返回的 `verdict`。
- 无新增自定义异常类、无跨模块依赖方向变化、无计费与配额口径变化（不触发根 `AGENTS.md` 的改规则请示条款）。

## Risks / Trade-offs

- [目标/团队链路本机无样本，结论注入只能靠单测与构造] → 用构造的 `RunRecord` 覆盖 `build_run_report(verdict=...)`；无法真机验证的部分在任务里显式标注「未验证」，不写成已验证。
- [历史重建会改写 `logs/` 下的真实产物] → 默认干跑 + 写前备份 + 先在一份样本上人工确认，再批量执行。
- [旧报告没有新字段，页面会显示「无结论」] → 前端按缺字段降级；重建脚本能把有 `aligned.json` 的旧报告补齐。
- [未归档变更 `report-document-rendering` 仍持有「五页签」版 delta，同能力冲突] → 本变更归档前必须先确认它不会再写入五页签口径（归档或被更新）；否则两次归档互相覆盖。
- [改「失败」卡语义会让历史报告数值变化] → 历史文档没有 `checks` 时回落到工具失败数，数值与今天一致。
- [分组归属改事件流后，老文档可能少分组] → 有 `steps[]` 就一定有 `reply_ids`，兜底链保证不会比今天更少；用 4 份样本回归分组数与步骤数相等。

## 迁移与回退

1. 引擎先行（文档字段 + 结论 + 归属），旧文档渲染不受影响；新跑的报告立刻带新字段。
2. 后端台账加 `verdict`（增量字段，老前端忽略即回退）。
3. 前端跟字段，带缺字段降级。
4. 更新 arch 契约 + 补测试。
5. 历史重建：先 `--run` 单份干跑，确认后 `--apply` 一份，再 `--all`。
6. 回退：前端回退无副作用；引擎回退后新报告回到旧口径（历史重建过的文档需从 `temps/report-backup/` 还原）。
