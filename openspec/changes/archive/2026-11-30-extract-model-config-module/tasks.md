## 1. 预检与迁移方案

- [x] 1.1 跑孤儿查询：`ks_retrieval_settings.embedding_model_id` 找不到 `ai_model_configs.id`、`ai_roles.model_config_id` 找不到模型、`ai_model_use_grants.model_config_id` 找不到模型；确认三条查询结果为 0，或记录清理/重指方案。验证：三条查询结果为 0。
- [x] 1.2 在复制库上执行 `python manage.py migrate --plan`，确认 `model_config.0001` 晚于 `ai_assistant` 建表迁移、早于 `ai_assistant` 删除 state 的迁移，且 `knowledge_search.0005` 在删除 state 之前执行；确认计划无环。验证：计划顺序为 0090 → model_config.0001 → 0091 → knowledge_search.0006。
- [x] 1.3 按根 `AGENTS.md` 第 4 条提交依赖方向变更申请（改什么、为什么、影响面、怎么回退），确认后再改代码。验证：`change-request.md` 已记录，用户在本会话要求 apply。

## 2. 新建 model_config app

- [x] 2.1 创建 `backend/apps/model_config/` 骨架（`apps.py`、`models.py`、`services/`、`api.py`、`serializers.py`、`views.py`、`urls.py`、`admin.py`），注册 `INSTALLED_APPS`。验证：`python manage.py check` 通过。
- [x] 2.2 在 `model_config/models.py` 定义 `AIModelConfig`，字段、约束、`db_table="ai_model_configs"` 与现有一致。验证：`makemigrations --check` 无差异。
- [x] 2.3 实现 `model_config/services` 与 `api.py`：列表、按 id 读取、创建、修改、删除、discover；返回 `ModelConfigDTO`，不返回密钥明文。验证：`tests/model_config/api` 灰盒用例通过。
- [x] 2.4 实现 Views/URLs：`GET/POST /api/model-configs/`、`GET/PATCH/DELETE /api/model-configs/<id>/`、`POST /api/model-configs/discover/`；写操作与全量列表仅运营，路径带尾斜杠。验证：权限用例通过。
- [x] 2.5 删除模型改为 `try: delete; except ProtectedError`，用 `protected_objects` 的 `_meta.verbose_name` 与 `str(obj)` 生成消息；不 import `ai_assistant` / `knowledge_search`。验证：删除被 Agent、检索、无引用三种用例通过；`rg "backend.apps.(ai_assistant|knowledge_search)" backend/apps/model_config` 无命中。

## 3. 迁移与 state 搬家

- [x] 3.1 写 `model_config.0001`：`SeparateDatabaseAndState` 只创建 `AIModelConfig` state，不建表；依赖 `ai_assistant` 当前最新迁移。验证：`migrate --plan` 与实库 `migrate` 通过。
- [x] 3.2 写 `ai_assistant` 迁移：`AIRole.model_config`、`ModelUseGrant.model_config` 的 `to` 改为 `model_config.AIModelConfig`。验证：实库 `migrate` 通过，`AIRole`/`ModelUseGrant` 读写用例通过。
- [x] 3.3 写 `ai_assistant` 迁移：`SeparateDatabaseAndState` 删除 `AIModelConfig` state；依赖 `knowledge_search.0005`，确保种子先执行。验证：计划顺序正确，实库 `migrate` 通过。
- [x] 3.4 写 `knowledge_search` 迁移：`embedding_model` 改 `ForeignKey(AIModelConfig, PROTECT)`；先跑 1.1 的孤儿查询。验证：实库 `migrate` 通过，检索配置读写用例通过。
- [x] 3.5 迁移演练：先 `mysqldump` 备份；实库 `migrate` → `makemigrations --check` → 反演 `knowledge_search.0006` 与 `ai_assistant.0091` 后再前滚。验证：全部通过；数据库无 CREATE DATABASE 权限，未能建独立副本库，已用备份 + 实库反演替代并记录。

## 4. ai_assistant 适配

- [x] 4.1 删除 `ModelConfigViewSet`、`ModelConfigDiscoverView` 及 `/api/ai/model-configs/` 路由；保留 `RoleViewSet`（本阶段 Agent 配置仍在）。验证：旧路径 404，`/api/ai/roles/` 用例通过。
- [x] 4.2 新增 `GET /api/ai/model-options/`：调用 `model_config.api.list_model_configs("chat")`，普通用户按 `ModelUseGrant` 过滤，运营/超管返回全部；仅运营或助手作者可访问。验证：超管/运营无名单行可见全部、普通用户只见名单内、非作者/非运营 403。
- [x] 4.3 `can_select_model` 增加运营/超管绕过；`create_model_config` 不再写 `ModelUseGrant`。验证：新建模型后普通用户列表不含、运营/超管可选中；相关用例通过。
- [x] 4.4 把 `role.model_config` 直读改为 `model_config.api.get_model_config`：`_release_payload_for_assistant`、`sop_workflows._resolve_side`、`assistant_threads._snapshot_for`、`eval_scores` 的判分模型回退。验证：相关灰盒用例通过；`rg "AIModelConfig" backend/apps/ai_assistant` 仅剩迁移。
- [x] 4.5 `ops_console.set_model_use` 保持调 `ai_assistant.api`（名单仍在 `ai_assistant`）；`dashboard` 计数与 `eval` 模型读取改 `model_config.api`。验证：授权、仪表盘、评测用例通过。

## 5. knowledge_search 适配

- [x] 5.1 `_require_embedding_model`、检索解析、视图模型下拉改走 `model_config.api`；保留“只接受 embedding 类”的校验。验证：知识库检索/评测用例通过。
- [x] 5.2 删除向量模型时由 `model_config` 的 `ProtectedError` 返回可读原因；知识库侧不反向 import 模型目录内部实现。验证：在用的向量模型删除被拒绝且消息含“检索配置”。

## 6. 前端与运营页

- [x] 6.1 `frontend/src/modules/ops-console/api.ts` 模型端点改 `/model-configs/`；`agents.vue` 的模型下拉改 `/ai/model-options/?model_kind=chat`。验证：前端测试与构建通过。
- [x] 6.2 `frontend/src/modules/knowledge-search/api.ts` 的模型列表改 `/model-configs/`；保持 `model_kind=embedding` 与超管入口。验证：前端测试与构建通过。
- [x] 6.3 `frontend/src/modules/ai-assistant` 不改表单（Phase 1 仍选 Agent）；确认 `listRoleOptions` 未误改。验证：助手编辑弹窗仍能选 Agent 并保存。
- [x] 6.4 更新前端测试 mock 与路径断言（ops-console、knowledge-search）。验证：`npm test` 610 条通过。
- [x] 6.5 运营模型页类型切换行为保持不变（本阶段不引入类型不可变）。验证：未改页面逻辑，构建与样式门禁通过。

## 7. 测试、文档与契约

- [x] 7.1 把模型配置用例迁到 `tests/model_config/api/`；更新 `tests/ai_assistant`、`tests/knowledge_search` 的 `AIModelConfig` import 与 fixture。验证：相关 176 条用例通过。
- [x] 7.2 新增用例：model-options 名单过滤与超管/运营绕过、删除被 Agent/检索引用时拒绝、`ModelUseGrant` 级联、旧 `/api/ai/model-configs/` 404。验证：`tests/model_config` 10 条通过。
- [x] 7.3 新增 `.agents/docs/apps/model_config/model_config_catalog.md`，更新 `backend/apps/AGENTS.md` 索引、`ai_assistant` 与 `knowledge_search` 模块文档。验证：文档链接与索引可解析。
- [x] 7.4 主规格在归档时由 delta 同步；本阶段更新模块文档并确认 `ops-model-config` / `knowledge-retrieval-settings` 的行为未改变。验证：`openspec validate extract-model-config-module --strict` 通过。
- [x] 7.5 重新生成 OpenAPI 并校验新路径/operationId。验证：`python manage.py spectacular --file openspec/openapi.yaml --validate --fail-on-warn` 退出码 0。

## 8. 关单验证

- [x] 8.1 后端门禁：`python manage.py check`、`python manage.py makemigrations --check`、`ruff check`、相关 pytest 全绿。验证：命令退出码 0。
- [x] 8.2 前端门禁：`npm test`、`npm run build`、`npm run lint:styles` 通过。验证：命令退出码 0。
- [x] 8.3 边界检查：`python utils/gen_arch_stats.py --check-boundaries` 无新增违规；确认 `model_config` 无反向 import。验证：零违规。
- [x] 8.4 API 级冒烟：运营模型页 CRUD/discover、Agent 页模型下拉、知识库向量模型下拉、删除被引用模型被拒绝、旧路径 404，由 `tests/model_config` 与前端测试覆盖；未启浏览器。
- [x] 8.5 迁移演练记录归档：备份路径、实库迁移、反演与前滚结果、无副本库权限的替代方案记录在 `migration-rehearsal.md`。
