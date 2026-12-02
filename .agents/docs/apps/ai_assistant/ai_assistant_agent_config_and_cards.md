# ai_assistant · Agent 配置与助手名片

> 归属模块：`backend/apps/ai_assistant` ｜ 类型：模块功能开发说明
> 代码真相源：`backend/apps/ai_assistant/models.py`、`api.py`、`views_drf.py`
> 上级约束：`backend/AGENTS.md` ｜ 模块索引：`backend/apps/AGENTS.md`

## 职责

本 App 不再维护独立的 Agent 配置表。**助手本身持有 Agent 字段**：系统提示词、Agent 类型（`agent_kind`）
与一条模型配置外键。模型配置由 `model_config`（平台模型目录）拥有，本 App 只通过 `model_config.api`
读取连接参数。模型选择面走 `GET /api/ai/model-options/`，按使用名单过滤。

## 助手名片

名片表 `ai_assistants`：显示名、压缩头像、笔色、系统提示词、Agent 类型、模型配置外键、工具勾选。
编号是 `YYYYMMDD_XXX`（大写）。卡片只展示名称、头像/笔色圆、模型名与类型，不再有 `role_id` / `role_name`。

## 对话与快照

- 测试对话在 `ai_assistant_threads` / `ai_assistant_messages`。
- 打开对话**不跑模型**；首次发送才把当时名片冻成 snapshot，交给 `backend_bridge`。
- 改名片**不改**已经发送过的栏；只有**新建的对话栏**才跟随新提示词。
- **SOP 不读这些对话栏。**
- 草稿可见性覆盖所有按编号访问的接口：头像、对话栏列表/新建、对话栏详情/改名/发送/取消/删除、日志列表，对非作者一律 404。已发布名片对任何登录用户开放。
- 运行名与工作流同源：对话 Agent 用名片 `display_name`，`snapshot.role_name` 存 Agent 类型，`snapshot.agent_kind` 同时保留类型。
- 发送时写入 `owner_instance` 与 `heartbeat_at`；轮次线程每 15 秒续期心跳。启动扫描只把心跳超时（45 秒）或「无心跳且 `updated_at` 陈旧」的 `running` 标为 `interrupted`，其他实例的正常轮次不动。

## 对话附件

表 `ai_assistant_attachments`（`thread` 外键、`message` 可空外键、`name` / `kind` / `size` / `stored_name` / `text` / `thumb` / `created_at`），实现在 `services/assistant_attachments.py`。

- `message` 为空 = 待发；发送时把本次用到的行挂到用户消息上，已发送的行不能再被引用。跨栏引用按「不存在」处理。
- 文件落 `MEDIA_ROOT/assistant_threads/<thread_id>/<uuid>_<name>`；删除对话栏时目录一并删除（失败只记日志）。
- 限制：单条消息最多 5 个、单个 ≤20MB；文档 `.md/.txt/.yaml/.yml/.json/.csv/.docx/.pdf`，图片 `.png/.jpg/.jpeg/.webp/.gif/.bmp`。
- **文档**在 `backend/shared/doc_text.py` 解析成文本存进 `text`；发送时由 `build_turn_input` 拼进本轮模型输入，单份 12000 字、合计 30000 字预算，超了截断并注明。
- **图片不喂给模型**：只留档 + 生成 320px 缩略图（≤24KB base64，存 `thumb`）。模型输入里只有文件名，并显式写「当前模型看不到图片内容」，避免臆测。
- 抽取逻辑放在 `backend/shared/doc_text.py` 而不是 `task_list`：`task_list.attachments.parse_document_bytes` 复用同一份实现（保留自己的扩展名白名单与错误文案），这样 `ai_assistant` 不必跨 App import 内部实现。
- 接口（都在 `/api/ai/` 下，走对话栏可见性）：`POST assistants/threads/<thread_id>/attachments/`（multipart `file`）、`DELETE assistants/threads/<thread_id>/attachments/<attachment_id>/`；发送接口 `POST assistants/threads/<thread_id>/` 接收 `attachment_ids`，缺省按空数组，老前端行为不变。

## 发布与版本口径

- 名片发布要求自身 `model_config` 存在且为 chat；缺失时 400「模型配置不存在」，不冻结空版本。
- 工作流发布要求两侧（team 为队长与全部成员）名片已发布，且助手模型配置存在。
- 工作流在名称、执行/验收/队长绑定或成员变化时回草稿并 `revision + 1`；名片只改显示名、头像、笔色**不回草稿**。
- 两类记录的保存都支持 `revision` 乐观锁：回传且与库中不一致 → 409「内容已变化」；不回传按无条件保存（兼容脚本）。
- 版本里的 `run_name` 是发布当时的留痕；解析任务绑定时按名片**当前**显示名刷新，两侧同名再补助手标识后缀。
- 发布版本按编排冻结绑定：sop / goal 写 `executor` / `verifier` 两侧；team 写 `leader` 与 `members`（每名成员带 `description`）。解析按编排返回对应形状；版本缺该编排必需绑定时（历史坏版本）回落实时配置，不清洗数据。
- **只有 `orchestration = sop` 记 `release_version`**；goal / team 记空版本，开跑读该工作流**最新发布版本**（从未发布时回落实时配置），平台不承诺按旧版本复现。
- 删除仍被名片引用的模型配置由 `model_config` 的 `PROTECT` 外键拒绝；删除助手前先解绑工作流。

## 评测：只评分，不闸门

评测方法目录在 `engines/eval/methods.py`，现有 **3 种**：`prompt_quality` / `handover_quality`
（DeepEval `GEval` 裁判，各 0–1 分并附理由）与 `case_suite`（真机跑「UI 执行评测题」）。

| 指标 | 评什么 | 输入 |
| --- | --- | --- |
| `prompt_quality` | 角色是否清楚、流程是否可执行、工具与约束是否明确、异常与收尾是否交代 | 执行角色的系统提示词正文 |
| `handover_quality` | 做了什么、停在哪、下一步从哪开始、有无臆造 | 一条历史运行产物的 `summary.final_text` |
| `case_suite` | 「UI 执行评测题」在真机上按步骤动作 + 断言跑通的比例 | `ai_eval_cases` / `ai_eval_case_steps` 题库 + 调用方传入的 `serial` |

- **裁判模型不钉死**：取自 `AIModelConfig`——显式给 `model_config_id` 时用它，否则回落到
  `api_key_env="DEEPSEEK_API_KEY"` 的那条配置，再把它的 `provider` / `model_name` 传给裁判。
  不要再写成「固定 `deepseek-chat`」。
- 落库**五张表**：`ai_eval_cases`（评测题）／`ai_eval_case_steps`（题目步骤：action / assertion / anchor）／
  `ai_eval_scores`（一次评测一行：目标、提示词指纹、来源运行、判分模型、方法、报告与 `test_run` 路径）／
  `ai_eval_score_items`（每指标一行：分数、理由、阈值）／`ai_eval_case_results`（真题逐条结果：步骤通过数、尝试次数、耗时、失败步骤）。**历史按目标可查，供改提示词前后对比。**
- **`prompt_quality` / `handover_quality` 不跑真机**：交接文本来自已归档运行产物
  （助手取 `logs/agents/assistants/**`、工作流取 `logs/agents/backend_bridge/**`）。
  **`case_suite` 相反，必须跑真机**：经 `engines.backend_bridge.device_guard.require_online(serial)`
  校验设备在线后才开跑，序列号由调用方传入，不能自动探测。
- 判分调用单独入账：`usage_ledger` 的 `source="assistant_eval_judge"`，`event_id` 带评分行 id 与序号做幂等。
- **发布不看评分**：名片与工作流只校验「草稿 + 编辑权」；评分只作参考。
  旧的自研自测（固定剧本 + 四把尺子 + 假世界）已删除；`ai_eval_cases` / `ai_eval_case_steps` /
  `ai_eval_case_results` 是后来新增的**真题库**，不是那套旧机制的复活。
- 接口（`/api/ai/`，全部带尾斜杠）8 条：`eval-methods/`、`eval-cases/`、`eval-cases/<int:case_id>/`、
  `eval-reports/<int:run_id>/`、`eval-runs/`、`eval-scores/`（GET 历史 / POST 发起评分）、
  `eval-candidates/`、`eval-suite-scores/`。
- 依赖：`deepeval>=4.3.5` 只在评分服务里延迟 import，并设 `DEEPEVAL_TELEMETRY_OPT_OUT=1`；它把 `click` 钉在 `<8.4.0`，与 `huggingface-hub`（cnstd→OCR）的下限冲突，属已知代价。

## 技能与发起人

- 助手名片多一个 `skills` 数组，存技能名；编辑器按平台 / 管理员专属 / 通用分组多选，保存时校验名字存在（未知技能 400，旧名单不变）。
- 技能由 `engines/backend_bridge/skills/` 提供：`SKILL.md` + `tools` 声明。勾选技能即同时注册说明与声明的工具，`device_pool` 不进入「工具域」下拉。
- `GET /api/ai/skill-catalog/` 返回技能名、描述、类型与附带工具数，供编辑器分组。
- 对话栏新增 `user_id` 记录发起人；首次发送时写进 `snapshot.user_id`。设备工具按该身份复用设备池可见性；`admin/` 技能只在发起人为管理员（超管 / 助手作者授权）时注册。
- 装配时 `assistant_threads._DevicePort` 用闭包把设备池 `api.py` 包成四个回调注入 `thread_agent`，`ai_assistant` 不直接 import 设备池内部实现。
- 历史会话没有 `user_id` 时按空身份处理：只少管理员技能与私有设备，不中断对话。

## 分层纪律

**写库入口只在 `api.py`** —— View / Tool 一律经 `api.py` 落库，View 直写 ORM 属违规。
落库的**实现层在 `services/`**（`agent_configs.py` / `assistant_cards.py` / `assistant_threads.py` 等），
由 `api.py` 调用，不直接对外。
全局的写库路径与信封规则见 `backend/AGENTS.md` §1.1、§1.3。
