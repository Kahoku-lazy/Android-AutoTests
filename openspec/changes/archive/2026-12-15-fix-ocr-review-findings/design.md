## Context

本轮 OCR 的两轮复查覆盖了门禁工具、报告读取链路、报告结论构建、AI 对话运行循环、前端报告查看器与若干低危边界。问题不是单一功能缺陷，而是同一批基础能力在多处收口不完整；修复按「先 CI/安全，再结论一致性，最后可维护性」推进。

现状关键约束：

- `utils/check_gates.py` 同时服务本地 `run check` 与 CI `--only` 入口，`--changed` 只是本地便利入口。
- 旧 SOP HTML 报告读取已经迁到 `report-generator` 的 `/api/reports/{run}/{name}/file/`，前端 `fetchTaskReport` 已使用新地址；旧 `/api/ai/agent-reports/` 无前端调用方。
- 报告结论由 `build_aligned_report()` / `_verdict_of_checks()` 派生；任务侧用 `all(item.passed)` 判终态，两处必须同源。
- `run_in_loop()` 服务整个 AI 对话轮次，现有设计依赖心跳与取消 token 支持长回合，不应再叠一层固定 600 秒硬顶。
- `clear_reports()` 目前先清扫全部运行目录，再按台账逐条删除与解绑；孤儿清扫失败目前只进内部日志。

## Goals / Non-Goals

**Goals:**

- 恢复 CI `--only` 的 fail-fast，并让 `--changed` 的门禁选择可解释、不静默漏跑。
- 关闭旧报告读取端点的越权面，同时不改变新读取通道的行为。
- 报告结论、分组与查看器文案保持一致；全部未执行不再判通过。
- 长回合不再被固定 10 分钟强杀；ticket 并发安全且不能被单用户打满。
- 清空报告的孤儿失败可观测，且不产生重复计数。
- 低危问题按可维护性顺手收口，不扩大业务行为。

**Non-Goals:**

- 不改变报告文档 schema 版本，不新增业务接口。
- 不重做报告查看器版式，不改变任务终态判定口径。
- 不尝试自动取消正在同步阻塞的第三方调用；超时只作为调用方可选能力保留。
- 不为历史报告做批量重写；重建脚本只修备份路径与键。

## Decisions

### 1. `--changed` 采用「可分类则分类，未分类则全量」

- 根级配置文件显式归类：`.linting` → backend；`ruff.toml` / `requirements.txt` → backend + engines；`openspec/openapi.yaml` → backend 并标记 touches_api；`.github/**` → 全 profile；`utils/**` → 全 profile，因为工具链脚本会同时影响前后端门禁。
- 其他未识别路径：纯文档（`*.md`、`docs/`、`dev_docs/`、`temps/`、`openspec/**` 除 openapi）继续跳过；其余未分类路径回退全量门禁，避免未来新增配置再次被当成文档。
- `--changed` 的 git 读取返回 `(paths, error)`：git 失败打印真实错误并 exit 2；git 成功但无改动提示「未检测到改动，无需运行门禁」并 exit 0；不再声称「按全量执行」却直接退出。
- `--only` 与 profile 内的门禁名统一对账：未知名字必须 exit 2，避免 profile 改名后静默丢弃阻塞项。

### 2. 旧报告端点直接删除

旧端点已无前端调用方，新端点具备作者可见性、路径 containment 与 `.html` 限制。保留过渡路由只会留下 IDOR，因此删除路由、视图、`api_docs` 资源名与 OpenAPI 基线条目；旧路径由测试断言 404。跨 App 规则不变：新读取仍由 `report_generator` 承担。

### 3. 报告结论与分组在构建端收口

- `_verdict_of_checks()`：有 `failed` 时沿用「未通过 N 步」；没有 `failed` 但存在 `unrun` 时返回 `ok=False` 与「未完成：N 步未执行」，不再出现「通过（N 步未执行）」；全部 `passed` 才通过。
- `resolve_step_of()`：事件流绑定后，对仍未绑定的 reply 继续用 `steps[].reply_ids` 补；`_aligned_phases()` 不再创建 `_UNGROUPED` 分组，剩余未绑定块并入首组。这样分组数始终等于声明步骤数，符合既有规格。
- 前端驳回说明改为按状态步骤的序号匹配 `checks[]`，不再比较 subject；同时抽出共享状态文案，统一处理 `running`。

### 4. 长回合默认无超时，ticket 加锁并限额

- `run_in_loop(coro, timeout: float | None = None)`：默认由调用方决定；现有 `_run_turn` 不传，恢复心跳 + 取消 token 的长回合语义。保留显式 timeout 能力。
- `log_ticket` 用模块级 `threading.Lock` 包住 prune/issue/consume；`issue_log_ticket()` 增加可选 `user_id`，按用户限额，避免单用户刷满全局 200 条。调用方传入当前 `user_id`。

### 5. 清空报告：清扫只处理孤儿，失败计数不重复

`ReportClearAPIView` 先取台账三元组与 SOP 定位，构造受保护的目录集合传给 `artifacts.clear_reports(skip=...)`；批量清扫只处理无台账目录。响应 `failed` 初始为孤儿清扫失败数，再叠加台账逐条删除失败；台账成功解绑仍只计入 `deleted`。这样既满足「清扫失败可观测」，又避免与台账循环重复计数。

### 6. 其余边界按最小改动收口

- `edit_row` 解包前剔除 `project_id` / `case_id` / `user_id` / `include_all`，请求体不能覆盖鉴权参数。
- legacy 报告读取捕获 `OSError` / `UnicodeDecodeError` 返回 404；控制字符在路径段校验中直接拒绝。
- `ModelDiscoverSerializer` 复用 `_valid_http_url` 校验非空 `base_url`。
- `rebuild_reports` 以仓库根锚定备份目录，并把源报告根纳入备份键。
- `ReportTree` 的尝试分组改为 `computed` 缓存；概览驳回说明独立成块。
- 字体文件 `lemi-naipao-latin.woff2` 实际为 TTF，重命名为 `.ttf` 并同步 `fonts.css`。
- 模型探测 PNG 的生成从 view 移到 `model_config/api.py`，避免架构守卫把 `Image.new(...).save` 误判为 ORM 写入。
- 报告测试统一隔离 `REPORT_ROOT` / `ASSISTANT_LOG_ROOT`：清空 API 用例必须使用 `tmp_path`，禁止触碰真实 `logs/` 产物。

## Risks / Trade-offs

- [`--changed` 未分类回退全量会变慢] → 只在无法安全归类时触发；根级配置已显式归类，正常改动仍走子集。
- [删除旧端点可能影响未登记的外部调用方] → 仓库内无调用方，前端已迁移；旧路径测试固定为 404，若确有外部调用应改用新端点。
- [全部未执行判 FAIL 可能改变个别历史报告重建结论] → 这是与任务终态一致的修正；历史报告不自动重写，重建脚本由运维显式执行。
- [ticket 按用户限额需要改内部调用签名] → `user_id` 为可选参数，未传时仍保留全局上限，测试与其它调用方不受影响。
- [清空报告改为先跳过台账目录] → 台账目录仍由逐条删除处理；同一 run 目录内的未登记残留文件可能保留，属可接受的边缘情况。

## Migration Plan

1. 先改门禁与文档，验证 `--only` 错名、`--changed` 分类与 profile 归属。
2. 删除旧报告端点并重生成 OpenAPI 基线，跑报告与 arch 测试。
3. 改报告模型、查看器与清空逻辑，跑 `tests/report` 与前端报告用例。
4. 改 AI 对话、ticket、discover、case manager 与工具脚本，跑对应 API 测试。
5. 最后跑受影响门禁与 `python -m pytest -c tests/pytest.ini` 相关集合；全量 CI 合并前兜底。

回退：按主题 `git revert` 对应提交；门禁与旧端点删除可独立回退，报告模型与查看器改动需成对回退。
