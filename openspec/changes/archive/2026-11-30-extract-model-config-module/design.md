## Context

当前模型配置由 `ai_assistant` 拥有：模型表、迁移、CRUD、discover 与删除保护都在这个 app。模型同时服务 Agent 配置、知识库检索、评测与仪表盘计数；删除保护通过函数内 import 使用方实现，形成 `ai_assistant ↔ knowledge_search` 的隐式双向依赖。运营模型页只是一个前端外壳，实际调用 `/api/ai/model-configs/`。

本设计只做 Phase 1：把平台模型目录抽成 `model_config`，让 Agent、检索、运营只经其 API 或外键消费。Agent 折叠进助手、助手表单改造属于 Phase 2，见 proposal 的 Non-Goals。

## Goals / Non-Goals

**Goals:**

- 新增 `backend/apps/model_config`，独占 `AIModelConfig` 的表、迁移、CRUD、discover 与删除保护。
- 模型删除保护改由数据库 `PROTECT` 外键承担，`model_config` 不 import `ai_assistant` / `knowledge_search`。
- 模型选择面收敛到 `ai_assistant` 的只读 `model-options`，按名单过滤，超级管理员不受名单限制。
- 新建模型不再写使用名单行；超级管理员通过特权直接可用。
- 运营模型页与现有页面结构不变，只换 HTTP 端点。

**Non-Goals:**

- 不把 Agent 配置折叠进助手，不改助手表单，不删运营 Agent 页（Phase 2）。
- 不把 `ModelUseGrant` 搬进 `model_config`；名单仍是 `ai_assistant` 的授权数据。
- 不在本变更引入模型类型不可变、Agent 选择面 UI 改造；这些随 Phase 2 或单独的收口变更处理。
- 不改变模型配置的字段、厂商/类型校验与页面交互。

## Decisions

### 决策 1：`model_config` 只拥有 `AIModelConfig`

`model_config` 拥有模型目录的表、迁移、写入口与删除保护；`ModelUseGrant`、`AIRole`、`AIAssistant`、`AISopWorkflow`、`AssistantRelease`、threads、eval 都留在 `ai_assistant`。

**理由**：使用名单约束的是“作者能为助手选哪个模型”，不是模型来源本身；把它留在 `ai_assistant` 可以让 `model_config` 不依赖账号、也不依赖 AI 模块。代价是名单行与模型配置跨 app，用 `ForeignKey` 表达即可。

**备选**：把名单一起搬进 `model_config`。会让 `model_config` 同时承担模型目录与用户授权，且需要额外迁移；本阶段收益不足，放弃。

### 决策 2：配置管理员用特权绕过，不写名单行

`create_model_config` 不再为超级管理员写 `ModelUseGrant`。`can_select_model` 与 `model-options` 对超级管理员与运营直接放行；普通用户仍只看到自己名单内的模型。

**理由**：配置权与使用权分离——运营维护 Agent/模型目录时不应被终端用户的名单卡住；同时去掉“新建模型”跨 app 写授权的副作用，避免 `model_config → ai_assistant` 的反向调用。`model-use-grant` 的 delta 与 `model-config-catalog` 的“配置面与使用面分离”已同步。

**备选**：由 ops 层在创建后补写超管名单。可行，但把一条领域规则散落到编排层，且其他创建入口会漏；放弃。

### 决策 3：删除保护用 `PROTECT` 外键 + `ProtectedError`

在引用方声明外键：

- `ai_assistant.AIRole.model_config` → `model_config.AIModelConfig`（`PROTECT`）
- `ai_assistant.ModelUseGrant.model_config` → `model_config.AIModelConfig`（`CASCADE`）
- `ai_assistant.AIAssistant` 本阶段仍用 `role_id` 字符串，不新增模型外键
- `knowledge_search.RetrievalSettings.embedding_model` → `model_config.AIModelConfig`（`PROTECT`）

`model_config.delete_model_config` 只执行删除并捕获 `ProtectedError`，用 `protected_objects` 的 `_meta.verbose_name` 与 `str(obj)` 生成可读消息；不手写引用查询、不 import 使用方。

**理由**：把反向检查从代码搬到数据库，彻底断环；数据库还能防止并发窗口。`ModelUseGrant` 用 `CASCADE`，删模型时旧名单行随之清理，不会阻塞。

**备选**：引用检查注册表、lazy import。注册表要引入启动期回调，当前只有两个引用方，过度设计；lazy import 会把环固化，放弃。

### 决策 4：`SeparateDatabaseAndState` 搬 state，不搬数据

`AIModelConfig` 表名保持 `ai_model_configs`。新 app 的初始迁移用 `SeparateDatabaseAndState` 只创建 state；`ai_assistant` 的迁移用同样机制只删除 state。两处外键用 `AlterField` 重指到新 app。

**理由**：数据零搬迁、零停机；风险集中在迁移依赖图，可用演练验证。

**备选**：新建表 + 数据复制 + 切读。需要双写/停机窗口，收益相同但风险更高，放弃。

### 决策 5：模型选择面放在 `ai_assistant`，目录保持纯只读

新增 `GET /api/ai/model-options/?model_kind=chat`：调用 `model_config.api.list_model_configs("chat")`，再按当前用户的名单过滤；超级管理员返回全部。模型目录本身不提供 `selectable` 端点。

**理由**：名单在 `ai_assistant`，选择策略也应在 `ai_assistant`；`model_config` 只回答“平台有哪些模型”，不回答“谁能用”。这样依赖仍是 `ai_assistant → model_config` 单向。

**备选**：在 `model_config` 做 `?selectable=1`。会把名单查询带回目录，形成反向依赖；放弃。

### 决策 6：内部读走进程内 `api.py`，HTTP 只给浏览器

`ai_assistant`、`knowledge_search`、`dashboard` 通过 `model_config.api` 的函数拿 DTO；不发起内部 HTTP。`/api/model-configs/` 只服务运营页与知识库配置弹窗。

**理由**：同进程调用无延迟、无鉴权重复、无新增失败模式；HTTP 端点只为前端存在。

### 决策 7：旧 `/api/ai/model-configs/` 一次性退役

新端点为 `/api/model-configs/`；旧端点不保留、不双写、不做 301。三个前端调用方在同一变更内切换：运营模型页、运营 Agent 页的模型下拉、知识库模型弹窗。

**理由**：双端点会让“谁拥有模型目录”继续模糊；仓库是内部平台，没有外部兼容负担。

## 模块防火墙自检

- **跨 App import**：`model_config` 不 import 任何业务 app；只 import `backend.shared.users`（权限）与 `engines.backend_bridge`（discover）。`ai_assistant`、`knowledge_search`、`dashboard`、`ops_console` 只 import `model_config.api` 或使用字符串外键。
- **禁止跨 App import service/runner**：模型目录的 service 层不暴露给外部；外部只用 `model_config.api`。
- **写操作收敛**：`model_config` 的 INSERT/UPDATE/DELETE 只在 `model_config/api.py`；View 不直接写 ORM。`ModelUseGrant` 的写仍在 `ai_assistant/api.py`。
- **前端不直连数据库**：运营模型页调 `/api/model-configs/`；Agent 页调 `/api/ai/model-options/`；知识库弹窗调 `/api/model-configs/?model_kind=embedding`。
- **新增跨模块依赖**：`ai_assistant` / `knowledge_search` / `dashboard` / `ops_console` → `model_config`，全部走 `api.py` 或外键；`model_config` 无反向依赖。该依赖方向变化需按根 `AGENTS.md` 第 4 条提变更申请。

## Migration Plan

1. **数据预检**：统计 `ks_retrieval_settings.embedding_model_id` 找不到 `ai_model_configs.id` 的孤儿；统计 `ai_roles.model_config_id`、`ai_model_use_grants.model_config_id` 的孤儿。有孤儿先清理或重指，否则外键迁移会失败。
2. **建 app 与 state**：`model_config.0001` 用 `SeparateDatabaseAndState` 创建 `AIModelConfig` state（不建表）；依赖 `ai_assistant` 当前最新迁移。
3. **重指外键**：`ai_assistant` 迁移把 `AIRole.model_config`、`ModelUseGrant.model_config` 的 `to` 改为 `model_config.AIModelConfig`。
4. **搬走旧 state**：`ai_assistant` 迁移用 `SeparateDatabaseAndState` 删除 `AIModelConfig` state；该迁移必须依赖 `knowledge_search.0005`，确保其 `RunPython` 种子在 state 删除前执行。
5. **检索配置外键**：`knowledge_search` 迁移把 `embedding_model_id` 从 `PositiveIntegerField` 改为 `ForeignKey(..., PROTECT)`；同样先做孤儿预检。
6. **代码切换**：新增 `model_config` 的 models/services/api/views/serializers/urls/admin；`ai_assistant` 删除模型 CRUD 与 discover；`ai_assistant` 新增 `model-options`；三个前端调用方改路径；删除模型改 `ProtectedError`。
7. **清理**：删旧 `/api/ai/model-configs/`、旧测试与文档引用；迁移模型配置用例到 `tests/model_config/api/`。
8. **演练**：复制库 → `migrate --plan` → `migrate` → `makemigrations --check` → 启动与冒烟测试 → 回滚演练。

**回滚**：反向执行 3/4/5（外键重指回 `ai_assistant.AIModelConfig`、state 搬回、检索配置改回整数），再回退代码与 URL；数据本身未搬迁，回滚成本低；仍建议先备份数据库。

## Risks / Trade-offs

- **迁移 state 搬家依赖图易错** → 显式依赖 `knowledge_search.0005`，先 `migrate --plan` 与复制库演练，再上真实库。
- **外键迁移被孤儿数据阻塞** → 迁移前跑两条孤儿查询，清理/重指后再加约束。
- **旧端点退役导致前端 404** → 三个调用方同一变更内切换；`tests/arch/unit` 的路径守护会校验字面量能 resolve。
- **超级管理员绕过改变“名单行”语义** → `model-use-grant` delta 明确“特权可用、不要求行”；测试覆盖超管无行仍可选、普通用户无行不可选。
- **删除消息从“名片名列表”变为 `verbose_name` 列表** → 统一文案并在测试中断言；不再依赖使用方模型。
- **`ModelUseGrant` 随模型删除级联** → 预期行为；加测试，避免误以为删除被静默忽略。
- **历史发布版本引用已删除模型** → release payload 是冻结快照，允许；不新增 FK，文档说明。
- **`model_config` 与 `AIModelConfig` 命名相近** → 目录与模型类同名不同层，文档统一用“模型目录”指 app、“模型配置”指记录。
