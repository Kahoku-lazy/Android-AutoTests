## 1. 字段与迁移

- [x] 1.1 `model_config/models.py` 加 `model_class / parameters / input_types / context_size / enabled`，`model_kind` 增 `asr`，删 `api_protocol`；验证：迁移 `0002_model_params_and_capability` 生成，`makemigrations --check` 通过
- [x] 1.2 序列化器与 `api.py` DTO/写入白名单同步，`parameters` 按族校验（`services/params.py`）；验证：`tests/model_config` 与相关套件 166 passed
- [x] 1.3 前端抽屉加参数区与能力三态：类型加 `asr`、移除 `api_protocol`；新增「参数」区（温度 / top_p / max_tokens / top_k / 思考模式）与「能力」区（自动 / 支持 / 纯文本 + 探测按钮），并抽成 `ModelParamsPanel.vue` 保持抽屉 <500 行；验证：`npx vitest run tests/ops-console` 13 passed、`vue-tsc` 通过、文件体积门禁通过

## 2. 统一创建入口

- [x] 2.0（先落的能力）`create_model` 接收 `parameters`，按 provider 构造官方 `Parameters` 传入模型实例；运行时把配置里的 `parameters` 经快照 / 工作流解析 / 绑定带到装配层；验证：实例属性 `parameters.temperature == 0.3` 实测通过，167 个后端用例通过
- [x] 2.1 `build_model(spec)` 统一入口：chat 走 `create_model`（保留既有 wrapper），embedding 走 `create_embedding_model`，tts/asr/realtime 走 `CredentialFactory` + `Parameters` 泛型；`create_agent` 改为经此入口创建；验证：chat 与 embedding 两条路径实测可构造，167 个后端用例通过
- [x] 2.2 `create_agent` 改收模型实例：新增 `build_agent_model(**config)`，`create_agent(name, prompt, model=..., api_key_env=...)`；三个调用点（card_agent / ui_executor / bound_roles）改为先建模型再建 Agent；验证：167 个后端用例通过
- [x] 2.3 删除 `_DEFAULT_BASE_URL`（端点不再由引擎兜底）与重复 `load_secret`（统一到 `engines/ae_harness/env.py`），`__main__` 演示块已删；验证：`ruff check` 与全量门禁通过

## 3. 图片能力与探测

- [x] 3.1 组装时按「显式声明 → 卡片 → 纯文本」推导：`create_model` 新增 `input_types`，快照与工作流解析把它带到 `create_agent`；验证：相关套件通过
- [x] 3.2 `POST /api/model-configs/<id>/probe-image/`（运营权限、64×64 纯色图、超时 20s、成功回填 `input_types`）；验证：本机对 `test-llm` 网关实测 200，`input_types` 回填为 `["image/png","image/jpeg"]`
- [x] 3.3 运行时带图 4xx 去图重试一次并记录降级：中间件识别图片相关错误后把图片块替换为占位文本重试一次，观测记录 `image_degraded=true`；验证：本地脚本实测两次调用、第二次输入无图片块、记录标记降级

## 4. 文档与回归

- [x] 4.1 `module-rules/model-config.md` 补字段口径（能力声明、实现标识、启停）
- [x] 4.2 `python -m run check` 全绿（2026-12-14 复跑：34/34 阻塞项通过）
- [x] 4.3 浏览器验收：列表页按钮已在搜索框右侧、提示文案消失、类型页签含「语音识别」；抽屉已无「API 协议」；接口验收：asr 配置可建、非法参数 PATCH 返回 400、图片探测 200 并回填能力
