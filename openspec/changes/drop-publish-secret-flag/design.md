## 目标

删掉一个恒假、无人消费的响应字段，并把「密钥不进版本」这条真正的保证写进规格与测试。

## 设计

- `AssistantPublishView.post` 的返回值收敛为 `{"assistant_id": card.assistant_id, "version": release.version}`，删掉 `has_secret` 及其计算。
- 测试：`tests/ai_assistant/api/test_release.py` 里 `assert published.data["has_secret"] is False` 改为断言 `set(published.data) == {"assistant_id", "version"}`，并新增一条读回 `AssistantRelease.payload`、断言键里只有 `api_key_env` 的落库校验。
- OpenAPI：`openspec/openapi.yaml` 是基线，`python -m run check` 的 `openapi-schema` 会比对；按门禁提示重新生成本文件并只提交这一处差异。

## 为什么删而不是改成真检查

改成「检查 payload 是否含密钥」会把一个结构性保证降级成运行时布尔：payload 由 `_release_payload_for_assistant` 构造，白名单式赋值，密钥根本取不到。真检查应该放在构造处（已有：只写 `api_key_env`），并用测试锁住，而不是在响应上多一个字段。

## 风险与回退

| 风险 | 影响 | 回退 |
|---|---|---|
| 外部脚本读 `has_secret` | 该字段恒假，读到 `false` 也无行为 | 一个字段加回即可 |
| OpenAPI 基线差异 | 需同步重生成 | 单独提交基线 diff |

## 验证

- 灰盒：发布成功 → 键集合恰为两个；版本 payload 键集合含 `api_key_env` 且不含 `api_key`/`secret`。
- 门禁：`python -m run check`（含 `openapi-schema`、`openapi-coverage`）。
