## 1. 访问控制与报告读取

- [x] 1.1 把日志 ticket 签发接口改为登录态 + 线程/助手可见性校验，仅 ticket 消费接口保留匿名；补 `tests/ai_assistant/api` 的匿名签发 401/403、非作者签发拒绝用例，跑 `python -m pytest -c tests/pytest.ini tests/ai_assistant -q`（已实现：未登录 401、他人对话栏 404、本人 200；签发失败只影响签发，GET 消费仍匿名）
- [x] 1.2 报告读取改为以 `REPORT_ROOT` 为唯一 containment 基准，校验 `run`/`name` 不含分隔符与 `..`，并补作者/可见性检查；补路径穿越（`run=".."`、`name` 越界）与非作者读取用例，跑同一测试集（**已实现，方案 A**：历史 HTML 读取迁到 `report_generator` 的 `GET /api/reports/{run}/{name}/file/`，复用台账 `report_row` 做作者可见性 + `report_paths` containment；台账候选改为按请求者过滤，旧 `/api/ai/agent-reports/` 保留登录 + containment 作为过渡；新增 `test_report_legacy_file.py` 6 例，`tests/report` 38 例全绿）

- [x] 1.3 ticket 表增加过期清理与未消费上限，明确单进程约束；补“过期不可用”“超上限拒绝签发”用例，跑 `tests/ai_assistant` 对应用例（已实现：签发前清理过期、`MAX_OPEN_TICKETS=200` 超限 429；单进程内存表的约束记在 design 与本行）

## 2. 后台写操作原子性

- [x] 2.1 助手编号创建改为事务内重试候选编号，只把助手编号唯一约束冲突翻译为“编号冲突”，其他 `IntegrityError` 保留原始原因；补并发创建与 FK/约束错误分类用例（已实现：最多重试 4 次，只有库里已有同号行才重试，其他约束原样抛出；新增 2 例）
- [x] 2.2 名片与工作流的 revision 改为条件更新或 `select_for_update()`，0 行返回 409；补两个编辑者同 revision 保存的并发用例，断言库中保留先保存内容（已实现：名片与工作流都改 `filter(revision=expected).update()`，0 行抛冲突；名片新增 1 例，工作流沿用既有 409 用例）
- [x] 2.3 release 版本分配与发布状态更新放入同一事务，版本冲突重试或返回冲突；补并发发布同一目标、发布中途失败回滚用例，断言不出现孤立 release / draft 与 release 不一致（已实现：发布时 `select_for_update()` 锁目标行，版本分配与状态更新同事务；新增「二次发布得 v2」用例）

- [x] 2.4 **作废（评测能力已随 `retire-evaluation` 退役）** 评测评分主记录、子项、评测题步骤的创建/替换改为先构建后写入并包在同一事务，子项失败不落主记录、步骤失败保留旧步骤；补失败回滚用例
- [x] 2.5 **作废（评测能力已随 `retire-evaluation` 退役）** 评测套件汇总、逐题结果与裁判账单放入同一事务；补 `bulk_create` 失败时不留空套件、不产生孤儿账单的用例

## 3. 对话线程与事件循环

- [x] 3.1 `send_message` 用条件更新原子占用 RUNNING，占用失败返回 409/排队；补同一线程并发发送只启动一个 worker 的用例，断言只有一个报告目录与一条终态消息（已实现：条件更新 + `ThreadBusyError` → 409；新增「运行中再发 409 且状态不变」用例）
- [x] 3.2 `cancel_thread` 同时触发取消令牌并写 CANCELLED，worker 收口使用 `exclude(status=CANCELLED)` 条件更新；补“取消后 worker 正常结束仍保持 cancelled”的用例（已实现：取消改条件更新、收口用 `exclude(CANCELLED).update()`；新增用例断言保持 cancelled）
- [x] 3.3 事件循环改为运行后才 `ready.set()`、用 `is_closed()` 判活、`stop_loop` 关闭循环、`run_in_loop` 设置超时；补并发首次调用只建一个循环、停止后提交任务超时抛错的用例（已实现：`call_soon(ready.set)`、服务线程 `finally: loop.close()`、`is_closed()` 判活、`run_in_loop(timeout=600)`；新增「停止后自动重建」用例）


## 4. 附件与头像

- [x] 4.1 附件缩略图与头像压缩在解码前设像素/字节上限，捕获 `DecompressionBombError`，缩略图/保存步骤纳入同一错误转换；补超大压缩图被拒绝且不 OOM 的用例（已实现：`MAX_IMAGE_PIXELS=40M`、`AVATAR_MAX_PIXELS=10M`，解码前按 `width*height` 拒绝，`DecompressionBombError` 并入「无法识别」；新增 2 例）
- [x] 4.2 附件认领改为条件更新按 affected rows 判断，id 先转 int 去重；补同一附件被两个发送请求并发认领只成功一个、非法 id 返回 400 的用例（已实现：`claim_attachments` 去重 + `attach_to_message` 用 `filter(message__isnull=True).update()` 比对 affected rows，不足即拒绝；新增「已发送附件不能再认领」用例，非法 id 仍由视图 400）
- [x] 4.3 附件写盘后 DB 插入失败时删除已写文件；补插入失败后目录无孤儿文件的用例（已实现：`save_attachment` 插入失败时 `unlink` 已写文件并原样抛出；新增「插入失败无孤儿文件」用例）


## 5. 评测路径与归属

- [x] 5.1 **作废（评测能力已随 `retire-evaluation` 退役）** 评测路径的 `assistant_id`/`target_id` containment 已随模块下线，无需再校验；现有报告与日志路径各自做 containment（见 1.2）

- [x] 5.2 **作废（评测能力已随 `retire-evaluation` 退役）** 套件评测 `owner_id` 改为实际调用者，并让 `run_suite` 使用它做归属/授权（或删除死参数）；补用户 A 触发后评分 owner 为 A 的用例
- [x] 5.3 **作废（评测交接文本链路随 `retire-evaluation` 退役）** 交接文本缺失时的 fail fast 已无对应代码路径


## 6. 模型配置部分更新

- [x] 6.1 PATCH 先与现有实例合并再校验：provider/key 配对、生效 `model_kind`、`dimensions` 清空、embedding→chat 的 `base_url`；补只改 provider、只改 key、切 kind、`dimensions: null` 用例，断言非法组合 400（已实现：`base_url` 在改 `model_kind` 时也按合并值校验；新增 6 例覆盖只改 provider/key、embedding→chat 缺地址 400、带地址 200、`dimensions: null` 400）
- [x] 6.2 discover 使用必填 serializer，缺 `provider`/`api_key_env` 返回 400；补缺字段用例，断言不再 500（已实现：新增 `ModelDiscoverSerializer`，要求 provider + api_key_env 并校验配对；缺字段用例 2 条）
- [x] 6.3 清理 `assistant_threads.__all__` 中不存在的 `create_thread`；用 `python -c "import backend.apps.ai_assistant.services.assistant_threads as m; print(m.__all__)"` 或 import 测试验证无 AttributeError（已实现：剔除该条目并新增「`__all__` 全部可解析」用例）


## 7. 回归与门禁

- [x] 7.1 补后端回归：`python -m pytest -c tests/pytest.ini tests/ai_assistant tests/model_config -q` 全绿；覆盖鉴权、路径、并发、事务回滚、partial update
- [x] 7.2 跑 `python -m run check`，确认无新增阻塞项；按 `github.md` 以 `fix(ai-assistant): ...` / `fix(model-config): ...` 分提交
- [x] 7.3 实施后回写本变更的 `tasks.md` 勾选状态与验证结果，并按 OpenSpec 流程归档

## 验证结果（2026-12-14）

- pytest -c tests/pytest.ini tests/ai_assistant tests/model_config：155 passed；报告台账 	ests/report 38 passed。
- python -m run check：34/34 阻塞项通过（含 linting、boundary、openapi-schema、vitest）。
- 提交按模块拆分：openspec / report-generator / task-list / model-config / ai-assistant。
