## Context

发布版本由 `publish_workflow` 生成、由 `resolve_sop_workflow` / `resolve_sop_release` 读取。当前实现默认所有工作流都是「执行 + 验收」两侧：发布只写 `executor` / `verifier`，解析也只读这两项。team 编排的绑定是「队长 + 成员」，两处都没有分支，于是 team 工作流发布后解析拿不到 `members`，任务在装配阶段就以 `KeyError` 失败。库里已经存在这种形状的版本（工作流 13，版本 1）。

## Goals / Non-Goals

**Goals:**

- team 发布版本冻结队长与成员（含说明），与 sop / goal 的形状分开。
- team 任务解析得到 `leader` + `members`；sop / goal 行为不变。
- 历史坏版本不靠清洗数据也能让 team 任务跑起来。

**Non-Goals:**

- 不改数据库表结构，不改 `AssistantRelease` 字段。
- 不改 SOP 版本锁定（按 `release_version` 精确读）的语义。
- 不修「没有配置密钥」那类运行期配置错误（任务 300 属配置，已另行补齐密钥）。
- 不为 team 单独做评测入口；评测仍按 sop / goal 的两侧绑定读取。

## Decisions

**D1：发布 payload 按编排分支，team 写 `leader` + `members`。**

- `leader` 复用 `_release_payload_for_assistant`，`members` 每项是同一份运行内容加 `description`（发布时冻结）。
- 备选：统一写 `executor` / `verifier` / `leader` / `members` 四键。否决——SOP 按版本号精确读取会把无关字段带进任务，且与「版本只含本次编排所需绑定」的口径冲突。

**D2：解析按编排返回形状，而不是在调用方兜底。**

- `_resolved_from_release` 读 payload 的 `orchestration`：team 返回 `{"leader", "members", "version"}`，其余返回 `{"executor", "verifier", "version"}`。
- 备选：在 `task_runner` 里判断并拼装。否决——绑定形状属于发布契约，散落到任务层会再出现一份口径。

**D3：版本缺必需绑定时回落实时配置，且只读。**

- `resolve_sop_workflow` 拿到发布版本后校验编排必需键；team 缺 `leader` 或 `members`、sop / goal 缺 `executor` 或 `verifier` 时，改读 `resolve_workflow(workflow)` 的实时配置。
- 备选：写数据迁移把存量 team 版本重建成新形状。否决——迁移需要重算发布当时的运行内容，只能用当前名片近似，等于伪造冻结值；回退也更难。回落只影响读取，下一次重新发布会自然生成正确版本。
- 备选：在发布侧加版本兼容字段并让解析兼容两种形状。否决——旧版本本来就没有成员数据，兼容字段救不回来。

**D4：解析 team 版本时按名片当前显示名刷新运行名。**

- 沿用 `_refresh_run_names` 的口径：版本里留痕发布时显示名，解析出的 `run_name` 用名片当前显示名，保证报告与日志不永久停在旧名。team 的队长与成员同一处理。

## 模块防火墙自检

- 改动全部落在 `backend/apps/ai_assistant/api.py`，只经本 App 的 Model 与 `services/sop_workflows.py`，没有新增跨 App import。
- `task_runner` 继续只调 `ai_assistant.api`，不读写 `AssistantRelease`。
- 发布与解析都不写库（发布本来就只新增版本行，仍走 `_next_release`）。

## Risks / Trade-offs

- [已发布但形状错误的 team 工作流会一直用实时配置，直到作者重新发布] → 在规格里写明回落规则；重新发布即生成正确版本，不需要人工改库。
- [发布 payload 形状变化可能影响按版本读取的旧任务] → SOP 任务按 `release_version` 读，payload 仍含 `executor` / `verifier`，形状不变；只有 team 版本新增键。
- [team 解析依赖成员说明非空] → 发布时沿用建流时的校验；历史数据缺说明时按空串呈现，不阻断运行。
