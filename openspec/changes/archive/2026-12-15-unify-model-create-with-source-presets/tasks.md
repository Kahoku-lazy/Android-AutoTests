## 1. 数据模型与迁移

- [x] 1.1 在 `backend/apps/model_config/models.py` 新增只读来源模型 `AIModelSource`（`name`、`api_key_env`、`base_url`、`kinds`、`sort_order`，表 `ai_model_sources`），并为 `AIModelConfig` 增加 `source` 字段；验证：生成迁移后 `python manage.py makemigrations --check` 通过。
- [x] 1.2 编写数据迁移，种子写入 `DASHSCOPE`、`DEEPSEEK`、`TESTLLM` 三条来源，并按来源映射回填既有 `ai_model_configs` 的 `source`、统一聊天 `provider=openai`、修正非聊天 `base_url` 与 `api_key_env`；验证：迁移后查询当前库，五条聊天行均为 `provider=openai` 且 `source` 分别为 TESTLLM/DEEPSEEK，实时与向量行 `source=DASHSCOPE` 且 `base_url` 为 DASHSCOPE 预置地址。

## 2. 后端模型配置与来源接口

- [x] 2.1 在 `model_config/services/catalog.py` 与 `api.py` 增加来源查询与 DTO 字段 `source`，序列化器按 `source` + `model_kind` 派生 `provider`、`api_key_env`、`base_url`，拒绝手工提交派生字段与不支持的来源/类型组合；验证：`python -m pytest -c tests/pytest.ini tests/model_config -q` 覆盖新建、部分更新、非法组合与重复模型。
- [x] 2.2 新增 `GET /api/model-configs/sources/` 路由与视图（仅运营可读、无密钥明文、按 `sort_order` 返回）；验证：接口用例断言三条来源字段、排序、非运营 403，并确认数据库中的修改能被接口读回。
- [x] 2.3 将 discover 链路改为按 `source` 取来源的 `api_key_env`/`base_url`，移除 `provider` 与密钥环境变量的硬绑定校验；验证：discover 用例断言来源解析、缺少来源返回 400、无密钥明文。
- [x] 2.4 同步 `backend/apps/model_config/admin.py`、模型参数校验的 provider 派生逻辑，并重新生成 `openspec/openapi.yaml`；验证：`python manage.py check`、`ruff check`、`python manage.py spectacular --file openspec/openapi.yaml --validate --fail-on-warn` 通过，接口契约包含 sources 路由与 `source` 字段。

## 3. 引擎统一模型创建

- [x] 3.1 在 `engines/ae_harness/` 顶层新增统一模型工厂，实现凭证构造、按模型类型/`model_class` 选择 AgentScope 实现、聊天强制 OpenAI 兼容协议与语音/向量参数透传；验证：导入冒烟与现有聊天/向量创建路径的灰盒用例通过。
- [x] 3.2 重构 `engines/ae_harness/agents/models.py`，保留 `create_model`/`build_model`/`load_secret` 等既有导出并委托统一工厂，聊天继续使用网关格式化器与思考态拒绝守卫，并放宽聊天 `provider=openai` 与任意来源密钥环境名的组合校验；验证：`python -m pytest -c tests/pytest.ini tests/ai_assistant tests/model_config -q` 通过，`python -m utils.check_gates --only engines-agents-style` 通过。
- [x] 3.3 更新 `engines/ae_harness/knowledge/config.py`、`knowledge/models.py` 与 `backend/apps/knowledge_search/retrieval.py`，向量配置允许非 dashscope provider、传递 `base_url`/`parameters`，通过统一工厂创建；验证：知识检索/索引相关灰盒用例通过，`python -m utils.gen_arch_stats.py --check-boundaries` 通过。
- [x] 3.4 为统一工厂补功能级验证，覆盖三来源聊天、DASHSCOPE 语音/向量、TESTLLM ASR 的实现类选择与缺密钥/非法实现报错；验证：相关 `tests/` 用例通过。

## 4. 前端模型配置页

- [x] 4.1 更新 `frontend/src/modules/ops-console/types.ts` 与 `api.ts`：模型配置增加 `source`、输入类型移除手工 `provider`/`api_key_env`/`base_url`，新增来源列表接口与按 `source` 发起的 discover；验证：TypeScript 检查与相关前端用例通过。
- [x] 4.2 移除 `constants.ts` 中的机构/密钥/地址硬编码映射，改为按接口来源数据与 `model_kind` 过滤、归一；验证：前端用例断言来源列表来自接口、聊天显示 `DASHSCOPE`/`DEEPSEEK`/`TESTLLM`、语音/向量只显示 `DASHSCOPE`。
- [x] 4.3 改造 `ModelEditorDrawer.vue` 与 `useModelNameDraft.ts`：打开时加载来源，模型类型与厂商并列一行，来源下拉文案来自接口，不显示密钥环境变量与 BASE_URL 字段，保存只提交 `source`，来源/类型切换按规则归一；验证：`npm test -- --run tests/ops-console` 相关用例通过。
- [x] 4.5 改造 `ModelParamsPanel.vue` 排布：聊天参数控件并列一行、图片能力与探测端点并列一行；模型名称多行删除键改为通用符号「✕」并保留可读名称「删除」；验证：相关前端用例断言可见控件同排与删除键符号。
- [x] 4.4 更新 `OpsModelIdentityCell.vue` 等展示，优先显示来源名；验证：前端用例断言聊天行显示 `TESTLLM` 等来源且不回退展示 `openai`。

## 5. 测试、文档与收口

- [x] 5.1 更新 `tests/model_config/api/**` 与依赖旧请求体/旧 provider 断言的接口用例，补充来源列表、来源派生、迁移结果、discover 与统一创建的功能级断言；验证：`python -m pytest -c tests/pytest.ini tests/model_config tests/knowledge_search tests/ai_assistant -q` 通过。
- [x] 5.2 更新 `frontend/tests/ops-console/p0/model-configs.spec.ts` 等前端用例，匹配来源下拉、只读回填、提交体与列表展示；验证：`cd frontend && npm test -- --run tests/ops-console` 与 `npm run build` 通过。
- [x] 5.3 同步文档事实：更新 `README.md` 中模型配置说明与 `.agents/docs/` 相关口径（如有），确认 `openspec/openapi.yaml` 为最新生成物；验证：`python -m utils.check_gates --only openapi-schema` 通过、`python -m run check` 通过。
- [x] 5.4 做一次前后端联合验收：迁移当前库、启动平台、打开 `/ops/model-configs`，确认来源管理、来源下拉、聊天配置的凭证 provider、实时/向量配置的来源与地址、模型目录与保存均正常；验证：页面操作记录与数据库读回结果一致。

## 6. AgentScope 凭证与模型卡片对齐

- [x] 6.1 将 `AIModelSource` 扩展为 `credential_type`、`api_key_env`、`connection` 与 `kinds`，新增迁移 `0004_credential_sources` 并回填既有来源与模型配置；验证：当前库迁移后三条来源与七条模型配置正确，`tests/model_config` 通过。
- [x] 6.2 新增来源 CRUD、凭证 schema 与模型目录 API，按 AgentScope 凭证字段与模型卡片返回模型类、模型名、`parameter_schema`、`input_types`、`context_size`、`dimensions`；验证：接口测试断言凭证选项、模型卡片与非运营 403。
- [x] 6.3 取消引擎聊天强制 OpenAI，按 `credential_type` 构造凭证、按模型族与 `model_class` 选择模型类并配置厂商 formatter，保留 OpenAI/DeepSeek 工具调用守卫；验证：模型工厂测试覆盖 OpenAI、DeepSeek、DashScope、Anthropic、Gemini、Ollama。
- [x] 6.4 后端 `RuntimeModelSpec` 统一传递 `credential_type`、`connection`、`model_class` 等字段，助手、工作流与知识库检索使用同一配置出口；验证：`tests/ai_assistant` 与 `tests/knowledge_search` 通过。
- [x] 6.5 前端新增来源管理抽屉，模型编辑抽屉接入模型类、模型卡片模型名、动态参数、能力、上下文窗口，模型配置列表展示来源与模型类；验证：TypeScript、前端测试与构建通过。
- [x] 6.6 同步 OpenAPI、README、模块规则与术语文档，补充 `google-genai` / `ollama` / `xai-sdk` 可选 SDK 依赖；验证：`python -m run check` 通过、OpenSpec 校验通过。
- [x] 6.7 模型配置页增加顶层「模型管理」「厂商管理」切换，新建/编辑模型与新增/编辑厂商改为弹窗表单；验证：ops-console 前端测试与 `python -m run check` 通过。
- [x] 6.8 厂商管理改为与模型管理一致的表格样式，包含搜索、分页与操作列；验证：ops-console 前端测试与 `python -m run check` 通过。
- [x] 6.9 模型参数区改为三列网格、布尔开关同一行，并为每个参数标题增加可点击的「?」说明标签；验证：ops-console 前端测试与 `python -m run check` 通过。
- [x] 6.10 模型表单字段顺序调整为模型名称、模型类型、厂商、模型类、上下文窗口、输入能力；帮助标签改为蓝色矩形方块，布尔开关与标题同行，参数与上下文带出 AgentScope 默认值并提供还原按钮；验证：前端测试与 `python -m run check` 通过。
- [x] 6.11 模型类型与厂商移动到模型名称上方；加载模型改为调用来源 discover 远端接口，OpenAI 兼容自定义来源不再回退 OpenAI 官方模型卡片；验证：前端 discover 用例与 `python -m run check` 通过。
- [x] 6.12 修复弹窗/抽屉可筛选下拉框选中值被全局输入框样式遮挡的问题；验证：ops-console 前端测试与 `python -m run check` 通过。
