## Why

`POST /api/ai/assistants/{id}/publish/` 的响应里有一个 `has_secret` 字段，它的计算方式是：

```python
secret = "api_key" in release.payload or "secret" in release.payload
```

而版本 `payload` 里只有 `api_key_env`（环境变量名），永远不会有 `api_key` 或 `secret` 键，所以这个字段**恒为 False**。前端 `publishAssistant` 只读 `version`，从不消费它；唯一的使用者是 `test_release.py` 里断言它为 False。

这种「看起来在检查密钥、实际永远通行」的字段比没有更糟：读代码的人会以为发布做了密钥检查，而真正的保证是「payload 里根本不写密钥」——那应该由规格与测试直接盯住，而不是靠一个恒假的布尔。

## What Changes

- 删除 `AssistantPublishView` 响应里的 `has_secret`，发布响应只留 `assistant_id` 与 `version`。
- 把「发布响应不含密钥、不含恒假占位字段」写进规格，并补一条「版本 payload 里只有环境变量名」的断言。
- 相关测试改为断言响应键集合，而不是断言某个永远为假的布尔。

**不新增**：端点、入参、数据库字段；响应**少一个字段**属破坏性变更，但该字段无消费方。

## Capabilities

### Modified Capabilities

- `assistant-release`：新增「发布结果只回报编号与版本、不含密钥或恒假占位字段」。

### New Capabilities

（无）

## Impact

- **代码**：`backend/apps/ai_assistant/views_drf.py`（`AssistantPublishView`）
- **测试**：`tests/ai_assistant/api/test_release.py`（删 `has_secret` 断言，改断言键集合）
- **契约**：`openspec/openapi.yaml` 基线需重新生成（`python -m run check` 的 openapi-schema 会给出差异）
- **前端**：0 改动（`publishAssistant` 只读 `version`）
