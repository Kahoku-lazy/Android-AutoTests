## Why

模型配置表只存了「供应商 + 模型名 + 地址 + 维度 + 音色」，AgentScope 真正需要的实现参数（temperature、max_tokens、thinking、voice、ASR 语言提示等）一个都进不了库，导致运营无法调参、图片能力只能按厂商目录猜（网关上被判成纯文本）。同时模型创建分散在两个函数、三处 provider 分支里，加一族就要改分支。

## What Changes

- 模型配置增加 `model_class`、`parameters`、`input_types`、`context_size`、`enabled` 五个字段；`model_kind` 增加 `asr`；删除无消费方的 `api_protocol`。
- 新增统一创建入口 `build_model(spec, secret)`：凭证走官方 `CredentialFactory`，参数走 `Parameters(**parameters)`，能力按「配置覆盖 → 模型卡片 → 纯文本」推导；四族同构，`create_agent` 改为接收模型实例。
- 图片能力改为端点级：`input_types` 可显式声明，并可一键探测回填；运行时带图请求 4xx 时去图重试一次并记录降级。
- 删除本地演示与重复逻辑：`_DEFAULT_BASE_URL`、第二份 `load_secret`、`__main__` 演示块。

## 关联文档

无关联 PRD。依据：`temps/platform-model-config-plan.md`（C1/C2/C5）与 `temps/model-config-architecture.html`。前置变更：`openspec/changes/model-config-as-source-of-truth`（已完成）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `model-config-catalog`: 目录字段扩到实现参数与能力声明；新增「运行前按当前配置组装模型实例」的行为约束。

## Impact

| 面 | 影响 |
| --- | --- |
| 代码 | `model_config/{models,serializers,api,views}.py`、`services/catalog.py`；`engines/ae_harness/agents/{models,creator}.py`、`knowledge/{config,models}.py`；`backend_bridge` 四个调用点 |
| API | 模型配置读写字段变化；新增 `POST /api/model-configs/<id>/probe-image/` |
| DB | 1 个迁移：加 5 列、删 1 列、`model_kind` 增枚举值 |
| 测试 | `tests/model_config/**`、`tests/assistant*` 相关；前端 `ops-console` 抽屉用例 |
| 文档 | `module-rules/model-config.md` 补字段口径 |
