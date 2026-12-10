## 1. 字段与迁移

- [x] 1.1 `model_config/models.py` 加 `model_class / parameters / input_types / context_size / enabled`，`model_kind` 增 `asr`，删 `api_protocol`；验证：迁移 `0002_model_params_and_capability` 生成，`makemigrations --check` 通过
- [x] 1.2 序列化器与 `api.py` DTO/写入白名单同步，`parameters` 按族校验（`services/params.py`）；验证：`tests/model_config` 与相关套件 166 passed
- [ ] 1.3 前端抽屉加参数区与能力三态（类型与 `asr` 选项已加、`api_protocol` 已移除；参数表单与三态开关待做）

## 2. 统一创建入口

- [ ] 2.1 `build_model(spec)` 四族同构（未做：当前仍是 `create_model` 三分支）
- [ ] 2.2 `create_agent` 改收模型实例（未做）
- [ ] 2.3 删除 `_DEFAULT_BASE_URL` / 重复 `load_secret` / `__main__` 演示（未做）

## 3. 图片能力与探测

- [x] 3.1 组装时按「显式声明 → 卡片 → 纯文本」推导：`create_model` 新增 `input_types`，快照与工作流解析把它带到 `create_agent`；验证：相关套件通过
- [x] 3.2 `POST /api/model-configs/<id>/probe-image/`（运营权限、64×64 纯色图、超时 20s、成功回填 `input_types`）；验证：本机对 `test-llm` 网关实测 200，`input_types` 回填为 `["image/png","image/jpeg"]`
- [ ] 3.3 运行时带图 4xx 去图重试一次并记录降级（未做）

## 4. 文档与回归

- [x] 4.1 `module-rules/model-config.md` 补字段口径（能力声明、实现标识、启停）
- [ ] 4.2 `python -m run check` 全绿（本轮执行中）
- [x] 4.3 浏览器验收：列表页按钮已在搜索框右侧、提示文案消失、类型页签含「语音识别」；抽屉已无「API 协议」；接口验收：asr 配置可建、非法参数 PATCH 返回 400、图片探测 200 并回填能力
