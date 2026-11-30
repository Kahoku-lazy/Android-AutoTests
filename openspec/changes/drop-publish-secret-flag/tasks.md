## 1. 代码

- [x] 1.1 `AssistantPublishView.post` 删 `has_secret` 计算与字段，只回 `assistant_id` + `version`

## 2. 测试

- [x] 2.1 `test_release.py` 改断言键集合为 `{"assistant_id", "version"}`
- [x] 2.2 新增落库校验：最新 `AssistantRelease.payload` 的密钥相关键只有 `api_key_env`

## 3. 契约与门禁

- [x] 3.1 重生成 `openspec/openapi.yaml` 基线，只提交该字段相关差异
- [x] 3.2 `python -m run check` 全绿
- [x] 3.3 模块文档不提 `has_secret`（当前未提，确认即可）
