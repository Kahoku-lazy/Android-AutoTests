# 迁移演练记录

日期：2026-11-30

## 备份

- 数据库：`android_autotests`（MySQL，`127.0.0.1`）
- 备份文件：`temps/backup_before_model_config.sql`（6,449,969 bytes）
- 命令：`mysqldump --no-tablespaces --single-transaction --routines --triggers`

## 预检

| 检查 | 结果 |
| --- | --- |
| `ks_retrieval_settings.embedding_model_id` 孤儿 | 0 |
| `ai_roles.model_config_id` 孤儿 | 0 |
| `ai_model_use_grants.model_config_id` 孤儿 | 0 |
| `ai_assistants.role_id` 找不到 `ai_roles`（Phase 2 预检） | 0 |

## 前滚

`python manage.py migrate --noinput`：

1. `ai_assistant.0090_aiassistantthread_heartbeat_at_and_more` — OK
2. `model_config.0001_initial`（`SeparateDatabaseAndState`，仅 state）— OK
3. `ai_assistant.0091_move_aimodelconfig_to_model_config` — OK
4. `knowledge_search.0006_retrieval_settings_embedding_model_fk` — OK

迁移后抽检：`AIModelConfig=7`、`AIRole=4`、`ModelUseGrant=6`、
`RetrievalSettings=1`（`embedding_model_id=12`），数据未丢。

## 反演与前滚

- `python manage.py migrate knowledge_search 0005`：撤销 0006，列名回到 `embedding_model_id`，行数不变。
- `python manage.py migrate knowledge_search 0006`：重新加 FK，`RetrievalSettings` 仍可读。
- `python manage.py migrate ai_assistant 0090`：撤销 0091，`AIRole=4`。
- `python manage.py migrate ai_assistant 0091`：重新前滚，`AIRole=4`、`AIModelConfig=7`。

## 限制与回退

- MySQL 账号 `autotests` 无 `CREATE DATABASE` 权限，未能创建独立副本库；
  以 `mysqldump` 备份 + 实库反演/前滚替代。
- 完整回退优先用备份还原；不要依赖反向迁移还原 `model_config.0001` 的 state
  （state-only，数据表保持不变）。
- `python manage.py makemigrations --check` 无差异；`python manage.py check` 通过。
- 未用 fresh DB 演练：既有 `0065_neutralize_prompt_vendor_samples` 仍引用 `0051_drop_device_prompts`
  已删除的 `AIAgent.prompt_*` 字段，fresh `migrate` 会在 0065 失败；该问题在本变更前已存在，不属本变更范围。
