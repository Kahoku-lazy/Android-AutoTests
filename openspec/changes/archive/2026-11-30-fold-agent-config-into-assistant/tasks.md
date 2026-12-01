## 1. 预检与迁移方案

- [x] 1.1 统计 `ai_assistants.role_id` 找不到 `ai_roles.role_id` 的数量，以及已发布助手中原 role 没有模型配置的数量；记录清理/降级方案。验证：两条查询结果与处置说明。
- [x] 1.2 在备份库或实库备份上执行 `python manage.py migrate --plan`，确认新增字段 → 回填 → 删 `role_id` → 删 `AIRole`/`AIRoleKind` 的顺序。验证：计划顺序正确。
- [x] 1.3 按根 `AGENTS.md` 第 4 条确认本次不新增跨模块依赖（`ai_assistant` 只依赖 `model_config.api`），无需新的依赖方向申请；记录确认。验证：`change-request` 或设计说明。

## 2. 数据模型与迁移

- [x] 2.1 `AIAssistant` 增加 `system_prompt`（TextField，默认空）、`agent_kind`（CharField，空白允许）、`model_config`（FK `model_config.AIModelConfig`，`PROTECT`，可空）。验证：`makemigrations --check` 无差异。
- [x] 2.2 写数据迁移：按 `role_id` 回填 `model_config_id`、`system_prompt`、`AIRoleKind.kind`；找不到 role 或已发布无模型的助手回 `draft`。验证：迁移在复制库/备份库通过，抽检数据正确。
- [x] 2.3 删除 `AIAssistant.role_id`，删除 `AIRoleKind`、`AIRole` 模型与表。验证：`migrate` 通过，三张表不再存在。
- [x] 2.4 迁移演练：备份 → `migrate` → `makemigrations --check` → 反演/回滚。验证：全部通过，记录写入 `migration-rehearsal.md`。

## 3. 后端适配

- [x] 3.1 `ai_assistant/models.py` 删除 `AIRole` / `AIRoleKind`，`AIAssistant` 字段落地；`admin.py` 删除 `AIRole` 注册。验证：`python manage.py check` 通过。
- [x] 3.2 删除 `services/agent_configs.py`、`services/role_id.py` 与 `RoleViewSet` / `/api/ai/roles/` 路由；删除相关序列化器。验证：旧路径 404，`/api/ai/assistants/` 可用。
- [x] 3.3 助手创建/更新：校验 `model_config` 存在、chat、且在当前作者名单内（运营/超管绕过）；保存 `system_prompt`、`agent_kind`、`model_config`。验证：创建/编辑/非法模型用例通过。
- [x] 3.4 发布：`publish_assistant` / `publish_workflow` 改为校验助手 `model_config` 存在且 chat；`_release_payload_for_assistant` 从助手字段生成 payload，不再写 `role_id`。验证：发布/工作流发布用例通过。
- [x] 3.5 运行解析：`sop_workflows._resolve_side`、`assistant_threads._snapshot_for` 改为助手字段 + `model_config.api`；`eval_scores` 用助手 `system_prompt` 与 `model_config`；`eval_suite` 用 `agent_kind` 筛助手。验证：SOP、对话、评测用例通过。
- [x] 3.6 仪表盘：删除 `ops.agents` 计数。验证：统计响应只含 `ops.users` / `ops.models`。

## 4. 前端

- [x] 4.1 `AssistantEditor.vue` 改为字段组：头像、名称、系统提示词（textarea + Markdown 上传）、类型（radio）、模型配置（select，仅 chat、按名单）、工具域。验证：前端测试与构建通过。
- [x] 4.2 `AssistantCard.vue` / `index.vue` 去掉 `role_id`/`role_name`，改显示模型名与类型；卡片文案更新。验证：卡片测试通过。
- [x] 4.3 `api/assistants.ts`、`types.ts`、`helpers/editor-form.ts` 改为新字段；模型选项复用 `/api/ai/model-options/?model_kind=chat`。验证：`vue-tsc` 与 `npm test` 通过。
- [x] 4.4 删除 `ops-console` 的 Agent 页、路由、侧栏项、组件、类型、常量、API 函数与测试；更新 `ops-nav` / `sidebarNavConfig` 测试。验证：`npm test` / `npm run build` 通过。
- [x] 4.5 仪表盘运营概览去掉 Agent 卡，改为两张卡。验证：仪表盘相关前端测试通过。

## 5. 测试与文档

- [x] 5.1 更新 `tests/ai_assistant` 的 fixture：不再创建 `AIRole`，改为创建带 `model_config`/`system_prompt`/`agent_kind` 的 `AIAssistant`。验证：AI 助手测试全绿。
- [x] 5.2 新增用例：助手 CRUD Agent 字段、模型非法/名单外拒绝、发布无模型拒绝、删除被助手引用的模型拒绝、卡片字段。验证：新增用例通过。
- [x] 5.3 更新 `.agents/docs/apps/ai_assistant/`、`.agents/docs/frontend/ai_assistant/`、`.agents/docs/apps/ops_console/`、仪表盘与侧栏文档。验证：文档链接与索引可解析。
- [x] 5.4 主规格在归档时由 delta 同步；确认 `ai-role-registry` / `ops-agent-config` 已标记移除，其余 delta 与实现一致。验证：`openspec validate fold-agent-config-into-assistant --strict` 通过。
- [x] 5.5 重新生成 OpenAPI，确认 `/api/ai/roles/` 消失、助手字段出现。验证：`python manage.py spectacular --file openspec/openapi.yaml --validate --fail-on-warn` 退出码 0。

## 6. 关单验证

- [x] 6.1 后端门禁：`python manage.py check`、`makemigrations --check`、`ruff check`、相关 pytest 全绿。
- [x] 6.2 前端门禁：`npm test`、`npm run build`、`npm run lint:styles` 通过。
- [x] 6.3 边界检查：`python utils/gen_arch_stats.py --check-boundaries` 与 `python -m utils.linting` 零新增违规。
- [x] 6.4 人工/API 冒烟：助手新建/编辑字段、模型下拉、发布、卡片展示、运营侧栏无 Agent 页、仪表盘两张卡、旧 `/api/ai/roles/` 404。
- [x] 6.5 迁移演练记录归档：预检、回填、反演/回滚与数据抽检写入 `migration-rehearsal.md`。
