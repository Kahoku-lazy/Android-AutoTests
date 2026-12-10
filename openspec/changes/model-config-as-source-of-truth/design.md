## Context

动机见 `proposal.md - Why`。方案依赖的现状事实：

- `api._release_payload_for_assistant(card)` 从名片 + **实时模型配置**拼出 payload，含 `provider / api_key_env / model_name / base_url / model_config_id` 与提示词、工具。
- `api.resolve_sop_workflow()` 有发布就优先用 payload，`_resolved_from_release()` 把两侧的模型四件套原样带出；`task_list/task_runner.py` 直接用这些字段装配 Agent。
- `services/assistant_threads._snapshot_for(card)` **已经是**每轮读实时配置；所以单聊侧不需要改读取方式，只需要规格对齐与回归断言。
- `services/sop_workflows._resolve_side(card)` 也是实时读配置，但它只在「没有发布版本」的回退路径上被调用。

## Goals / Non-Goals

**Goals:**

- 发布版本只承载编排内容；模型参数在装配时读当前配置，改配置不需重新发布。
- 只有一个合并点：`resolve_sop_workflow` / `resolve_sop_release` 返回的运行字典里，模型字段来自实时配置。
- 失败语义明确：配置缺失、停用、类型不符时拒绝运行，不用历史残留兜底。

**Non-Goals:**

- 不改「改助手模型指针会退回草稿」这条既有行为（本单只动版本内容与读取来源，另议）。
- 不改发布前的校验规则（仍要求已绑定 chat 且配置存在）。
- 不动 `assistant_threads` 的读取实现（已经是实时）。
- 不新增表、不迁移、不新增自定义异常类。

## Decisions

### 1. payload 不再写模型四件套

`_release_payload_for_assistant` 只保留：`assistant_id`、`run_name`（发布时显示名）、`system_prompt`、`agent_kind`、`tools`、`skills`。删掉 `model_config_id / model_name / provider / api_key_env / base_url`。

- 理由：写进去就会有人读；只留一份真相最省心。
- 备选：继续写但运行时忽略。否决——旧字段会被下一个人当成可用数据，重演两套语义。

### 2. 模型字段在解析处合并，且只在一处合并

`resolve_sop_workflow` / `resolve_sop_release` 拿到 payload 后，对每一侧（executor / verifier / leader / members）：

1. 用 `assistant_id` 查名片；
2. 用 `card.model_config_id` 读当前配置；
3. 校验 `model_kind == "chat"` 且配置存在；
4. 把 `provider / api_key_env / model_name / base_url` 合并进返回字典。

这样 `task_runner` 完全不改，它拿到的字典形状不变。

- 备选：让 `task_runner` 自己读配置。否决——装配逻辑散到调用方，别的入口还会漏。
- 备选：返回两个字典（内容 + 模型）。否决——调用方要拼，形状不一致。

### 3. 旧版本 payload 兼容

历史 payload 里仍有模型字段，实现 MUST 忽略它们（不读、不删、不回填）。回滚到旧代码时这些字段还在，行为可恢复，因此不需要数据迁移。

### 4. 失败语义

| 情形 | 处理 |
| --- | --- |
| 名片不存在 | 复用 `WorkflowBindingError`（已有） |
| 名片没有 model_config 指针 | 复用 `WorkflowRoleMissingError`（已有） |
| 配置被删 / 找不回 | 复用 `WorkflowRoleMissingError`，文案含助手名 |
| 配置 `model_kind != chat` | 同上，文案指明「只能绑 chat」 |
| 配置 `enabled=false` | 同上（字段落地后接入，本单先留判定位） |

单聊侧沿用 `AssistantRoleMissingError`（`_snapshot_for` 已有分支）。**不新增异常类**。

### 5. 为什么单聊不改代码

`_snapshot_for` 已经每轮读配置；本单只补一条回归用例，锁住「改配置 → 下一轮生效」，防止以后有人为了"性能"把它改成读 payload。

## 模块防火墙自检

- 跨 App import：只在 `ai_assistant` 内改动，读模型配置沿用既有 `from backend.apps.model_config import api`（允许方向）。
- 写操作：本单不新增写入；payload 构造仍在本 App 的 `api.py`。
- 依赖方向：不碰 `engines/`。
- 异常：复用已有类，不新增。

## Risks / Trade-offs

- [改配置立即影响已发布工作流] → 这是本单的目标语义；靠发布版本仍可复现提示词/工具，模型问题用观测表定位。
- [旧任务重跑结果可能变化] → 与「编排可复现、模型跟随」的取舍一致；规格里已写明不承诺模型维度的复现。
- [合并点漏改某个入口] → 只有 `resolve_sop_workflow` / `resolve_sop_release` 两处返回运行字典，测试各覆盖一条。
- [回滚] → 无迁移；旧 payload 字段仍在，回滚旧代码即可恢复冻结行为。

## Migration Plan

1. 先改 `api.py`（payload 与 resolve 合并），再改规格文档；代码与规格同批提交。
2. 无 DB 迁移；部署无需停服。
3. 验证：`python -m pytest -c tests/pytest.ini tests/ai_assistant tests/task_list -q`。

## Open Questions

- 「改助手的模型指针是否仍退回草稿」本单不动，留待模型配置字段收敛后统一决策。
