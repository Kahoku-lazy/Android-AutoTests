## Context

见 `proposal.md - Why`。现状约束：

- `ai_model_configs` 现有 8 个业务字段，`api_protocol` 无任何运行时消费方；`voice` 只进 UI。
- 模型创建有两处：`agents/models.py::create_model`（chat，三分支）与 `knowledge/models.py::create_embedding_model`（embedding，硬编码 dashscope）。
- AgentScope 2.0.12 提供 `CredentialFactory.from_dict`、`credential.get_chat_model_class()/get_*_model_classes()`、`model_cls.Parameters(**params)`、`model_cls.list_models()` 卡片；服务层的 `get_model` 依赖 fastapi/storage，不能直接 import。

## Goals / Non-Goals

**Goals:**

- 字段一次加齐，接口形状不变（外部只看到配置行与生效结果）。
- 一个 `build_model(spec, secret)` 覆盖四族；`create_agent` 只接收模型实例。
- 图片能力端点级可声明、可探测、可降级。

**Non-Goals:**

- 不接 OTel；不建 TTS/ASR 的运行时链路（只保证字段与组装可用）。
- 不迁移 `voice` 到 `parameters`（保留强类型列，UI 仍用它；待 TTS 落地再合并）。
- 不改检索/评测的实时读取语义。

## Decisions

### 1. 字段与校验

新增 `model_class`(40)、`parameters`(JSON)、`input_types`(JSON|null)、`context_size`(int|null)、`enabled`(bool)；`model_kind` 增 `asr`；删 `api_protocol`。`parameters` 用族内 `Parameters.model_validate` 校验，未知字段报 400。`input_types` 为 null 时由 `list_models()` 卡片推导。

### 2. 统一入口

`ModelSpec` 为 dict（直接来自配置行），`build_model(spec)`：

1. `CredentialFactory.from_dict({"type": f"{provider}_credential", "api_key": secret, "base_url": base_url})`
2. 选类：`model_class` 在 `credential.get_*_model_classes()` 里匹配 `type`；空则取默认
3. `parameters`：`cls.Parameters(**parameters)`，族内校验
4. 构造：embedding 传 `dimensions`；chat 传 `stream/max_retries`；其余族走默认
5. 能力：`input_types` 显式优先 → 卡片 → `["text/plain"]`，并记 warning
6. 实例挂 `platform_ref`（`model_config_id` 等），供观测关联

`create_agent` 签名改为 `(name, system_prompt, model, ...)`；四个调用点先各自 `build_model` 再加工具。

### 3. 探测与降级

`POST /api/model-configs/<id>/probe-image/`：用 64×64 纯色 PNG 打一次 chat 请求，成功则把 `input_types` 补上 `image/png`；失败返回原因。运行时带图 4xx：去图重试一次，事件里标 `image_degraded`（本单只做重试与日志，不改观测表）。

### 4. 删除的残留

`_DEFAULT_BASE_URL`、`ChatModel` DTO 里的重复校验、`knowledge/config.py` 的第二份 `load_secret`、4 处 `__main__` 演示（保留 `knowledge/__main__.py`）。

## 模块防火墙自检

- 跨 App 只经 `model_config.api` 读配置；`engines/` 不 import `backend`，配置以 dict 注入。
- 写操作仍走 `model_config.api`；前端不直连库。
- 不新增异常类，复用 `ValueError` 与既有业务异常。

## Risks / Trade-offs

- [字段扩充导致前端抽屉变大] → 参数区折叠，默认折叠只显示常用项。
- [删除 `api_protocol` 影响历史数据] → 迁移直接删列，历史值无消费方。
- [探测接口引入外网调用] → 仅运营可调，超时 20s，失败不写库。
- [四族同构后 tts/asr 无调用方] → 只保证组装可跑，接口保留。

## Migration Plan

1. 迁移：加列、删列、扩枚举。
2. 后端：序列化器与 api 同步；引擎建 `build_model`，旧 `create_model` 先保留薄适配（一次提交内完成切换）。
3. 前端：抽屉加参数区与能力三态、探测按钮。
4. 回滚：迁移反向执行可恢复列；`build_model` 与调用点同提交，回退即回到旧入口。
