## Context

见 `proposal.md` - Why。当前实现是 Django/DRF 单体，`ai_assistant` 与 `model_config` 各自以 `api.py` 作为写操作出口，前端通过 DRF 视图访问；运行期由 `engines/backend_bridge` 装配 Agent。OCR 发现的 22 条 high/critical 都落在这两个 app 内，不需要改引擎依赖方向，也不需要新增跨 app service 调用。

## Goals / Non-Goals

**Goals:**

- 把“报告/凭证读取”和“后台写操作”收敛成可测试的安全与一致性契约。
- 用条件更新、行锁或事务消除编号、revision、发布、评测、附件认领的 check-then-act。
- 让模型配置 PATCH 按合并后的配置校验，运行期不再因 partial update 才失败。
- 修复线程单飞/取消终态、事件循环生命周期和附件解码上限。

**Non-Goals:**

- 不处理 OCR 的 27 条 medium 与 7 条 low（索引、N+1、死代码等）。
- 不改变模型调用协议、Agent 装配入口、token 计费口径。
- 不引入新的跨 app 依赖；不把 `engines/` 反向依赖 `apps.*`。
- 不新增对外 API 资源；ticket 接口只收紧鉴权，不改变 URL。

## Decisions

### 1. 报告与 ticket：先鉴权，再做 containment

- ticket 签发改为 `IsAuthenticated`，并在签发前调用与报告读取相同的线程/助手可见性检查；仅 ticket 消费 `get` 保留 `AllowAny`。
- 报告读取以 `REPORT_ROOT.resolve()` 为唯一基准：先校验 `run`/`name` 不含 `/`、`\`、`..`，再用 `path.is_relative_to(root)` 做最终 containment；不再用 `(root / run).resolve()` 作为基线。
- 报告读取补作者/可见性检查，避免“知道 thread_id 就能读”。
- 备选方案：只校验 `path.parent == root / run`。该方案已被证明可被 `run=".."` 绕过，不采用。

### 2. ticket 生命周期：进程内表 + TTL 清理 + 上限，明确单进程约束

- 保留当前进程内 `_TICKETS`，但每次签发前清理过期项，并设置未消费上限；超过上限拒绝签发。
- 当前部署是单 Daphne 进程 + 线程（`run_daphne.py`），进程内表可用；在模块文档/注释外注明“多 worker 必须换共享存储”，本期不新增表。
- 备选方案：新增 ticket 表或 Redis。两者都引入额外运维/迁移成本；本期先修 DoS 与清理，多 worker 作为后续变更。

### 3. 写操作：事务 + 条件更新，冲突显式返回

- 助手编号、revision、release 版本、发布状态：用 `transaction.atomic()` + `select_for_update()`，或用 `filter(pk=..., revision=expected).update(...)` 的条件更新；0 行即冲突，返回 409。
- 助手编号创建：在事务内重试候选编号；只把 `assistant_id` 唯一约束冲突翻译成“编号冲突”，其他 `IntegrityError` 保留原 cause。
- 发布：release 创建与目标 `release_state` 更新放在同一事务；任一失败整体回滚。
- 评测：评分主记录、子项、套件明细、账单写在同一事务；子项先构建/校验再写，失败不留孤儿。
- 附件认领：`filter(pk__in=ids, message__isnull=True).update(message=message)`，按 affected rows 判断是否全部认领。

### 4. 模型配置 PATCH：以合并结果为校验输入

- 视图把现有实例传给 serializer（或先合并 `validated_data` 与实例字段），再跑跨字段校验。
- 生效 kind：`attrs.get("model_kind") or instance.model_kind or "chat"`；不得在 partial 时无条件回落 `chat`。
- provider/key 配对、embedding 的 `dimensions`、chat 的 `base_url` 都基于合并值判断；`dimensions: null` 用“键是否存在”区分“未提供”和“显式清空”。
- discover 使用独立 serializer，`provider`/`api_key_env` 必填；缺字段返回 400。
- 备选方案：只改 `update_model_config` 做二次校验。 serializer 层不合并会导致错误信息与请求字段不一致，不采用。

### 5. 线程与事件循环：单飞、取消不可回退、循环可关闭

- `send_message` 以条件更新原子占用 RUNNING；占用失败返回 409。`finish_message` 用 `exclude(status=CANCELLED).update(...)` 收口，避免取消后被 worker 回写。
- `cancel_thread` 同时触发 `CancelToken` 并写 CANCELLED；worker 的 `finally` 只在非取消态写终态。
- 事件循环：`_serve` 在 `run_forever()` 前用 `loop.call_soon(ready.set)` 报告就绪；`_ensure_loop` 用 `is_closed()` 判断；`run_in_loop` 给 `.result(timeout=...)`；`stop_loop` 在 `finally` 关闭循环。
- 备选方案：每次请求新建循环。成本高且丢中间件状态，不采用。

### 6. 附件与头像：先限像素，再解码；失败清理

- 在 `Image.open` 后先读 `image.size`，超过像素/字节上限直接拒绝；同时捕获 `Image.DecompressionBombError`，转成 `AttachmentRejectedError`/`AvatarRejectedError`。
- 缩略图与保存也包进同一错误转换；附件写盘后 DB 插入失败时 `unlink(missing_ok=True)`。
- 附件 id 先转 int、去重，再走条件认领；单条消息上限在事务内复核。

### 7. 评测路径与归属：统一安全标识 + 实际调用者

- `assistant_id`/`target_id` 统一走“只允许字母数字、`-`、`_`，拒绝分隔符与 `..`”的校验；读写目录都做 `is_relative_to` containment。
- `owner_id` 从 request 取，不再硬编码 `"1"`；`run_suite` 的 `owner_id` 要么用于授权，要么删除参数，避免死参数。
- 交接文本缺失时：显式 `source_ref` 无法解析则 fail fast；自动候选缺失时保存“不完整”标记/原因，不把部分评测当完整结果。
- 备选方案：只在写侧做 containment。读侧同样可被穿越，必须两侧都做。

## 模块防火墙自检

- 跨 App import：不新增。改动只在 `backend/apps/ai_assistant` 与 `backend/apps/model_config` 内，互相不 import 对方 service。
- 写操作收敛：新增/修改的 INSERT/UPDATE/DELETE 留在各自 app 的 `api.py` / service；`views_drf` 只做参数与权限编排，不直接写模型。
- 依赖方向：不改 `backend → engines/backend_bridge → engines/ae_harness` 的方向，不把 `engines` 反向依赖 `apps`。
- 前端不直连数据库；本次不改仪表盘写操作。

## Risks / Trade-offs

- [ticket 签发改为登录] 现有匿名打开报告的流程会断 → 前端改为先带登录态换票，补 E2E；仅消费接口保持匿名。
- [事务/行锁增加锁等待] 发布、评测、认领的临界区变长 → 事务只包 DB 写，不包模型调用；设置合理超时。
- [进程内 ticket 仍不支持多 worker] 扩容后换票可能 401 → 文档标注单进程约束；后续用共享缓存/表替换。
- [PATCH 校验变严] 既有非法配置可能无法再保存 → 发布前用测试数据回归；错误信息给出具体字段。
- [路径校验误伤合法文件名] 报告名含中文/点号 → 只拒绝分隔符与 `..`，不限制普通点号；补合法用例。

## Migration Plan

- 无 DB schema 变更；部署顺序为先后端（收紧鉴权/校验），再前端（换票带登录态）。
- 回滚：按提交粒度回退 `ai_assistant` 与 `model_config` 的改动；ticket 表未新增，无数据迁移。
- 验证：`python -m pytest -c tests/pytest.ini tests/ai_assistant tests/model_config`，加并发/路径/partial update 用例；`python -m run check`。
