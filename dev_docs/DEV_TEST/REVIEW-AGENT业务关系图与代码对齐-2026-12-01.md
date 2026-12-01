# REVIEW — AGENT 业务关系图与当前代码对齐核查（2026-12-01）

> 核查对象：[ARCH-AGENT业务关系图.html](dev_docs/ARCH_PRD/ARCH-AGENT业务关系图.html)（以 HTML 内嵌 scene 为准：7 个节点 / 6 条边 / 3 张卡片）
> 代码基线：工作区 2026-12-01；HEAD `04231047`；工作区含未提交的「Agent 字段折叠 + 模型配置抽取」改动
> 核查方式：只读检索 + 静态调用链 + 1 条临时 pytest 复现（[test_team_release_probe.py](temps/test_team_release_probe.py)）
> 重要前提：交付回执与 `.archify` 候选规格仍停留在旧版，与当前 HTML 不一致（见 §3.2）

---

## 一、30 秒结论

1. **图的骨架基本按图开发完成**：7 个节点全部落地；6 条边中 5 条完整成立，1 条（用例管理 → 任务清单）是「平台用例」可选来源；8 条卡片断言中 6 条成立、1 条部分成立、1 条不成立。
2. **唯一功能性硬缺口（高）在 team 编排**：发布 team 工作流时，`AssistantRelease.payload` 只写 `executor`/`verifier`，没有 `leader`/`members`；而 team 任务开跑走 `_finish_team`，直接取 `resolved["members"]`，必然 `KeyError: 'members'`，任务失败。图上的「两者都走发布，发布时冻结提示词、工具与模型元数据」对 team 不成立。
3. **其余是口径与文档问题**：team 绑定被写成「执行/验收」；用例边是条件边；报告「sop」桶实际含 goal/team；「密钥」实际是环境变量名。
4. **同源材料有三处脱节**：HTML 与 `.archify` 候选规格/回执不一致；`arch-hub`、`agent-map`、`agent-chain`、`ARCH-助手数据链路.spec.json` 仍保留已删除的 Agent 配置/`role_id`；`openspec/specs/assistant-bound-sop` 仍要求工作流卡有「任务」按钮，与 `ai-assistant-card` 规格及代码冲突。
5. **结论**：如果目标是「按这张图交付」，SOP/goal 链路已闭环，**team 链路发布后不可执行**；修完 team 发布快照并同步候选规格/回执，才算真正对齐。

---

## 二、逐项对齐矩阵

### 2.1 节点（7/7 落地）

| 图节点 | 代码落点 | 判定 |
|---|---|---|
| 模型配置（厂商 · 模型 · 密钥，运营维护） | `AIModelConfig`（[models.py](backend/apps/model_config/models.py#L4-L39)）；增删改查均 `is_operator`（[views.py](backend/apps/model_config/views.py#L30-L80)） | ✅ |
| AI 助手（单一智能体 · Agent 字段） | `AIAssistant` 持有 `system_prompt` / `agent_kind` / `model_config` / `tools`（[models.py](backend/apps/ai_assistant/models.py#L66-L102)） | ✅（工作区；HEAD 仍是 `role_id`） |
| 工作流（多智能体编排，SOP/goal/team） | `AISopWorkflow` 持有 `executor_assistant_id` / `verifier_assistant_id` / `leader_assistant_id` / `members`（[models.py](backend/apps/ai_assistant/models.py#L104-L124)） | ✅（执行见 §3.1） |
| 用例管理（UI 自动化用例） | `case_manager` 用例行 + 编译为里程碑 YAML（[api_rows.py](backend/apps/case_manager/api_rows.py#L450-L484)） | ✅ |
| 任务清单（任务创建 · 执行） | `Task` 台账 + `finalize_task` / `claim_terminal` 收口（[models.py](backend/apps/task_list/models.py#L4-L42)、[api.py](backend/apps/task_list/api.py#L435-L464)） | ✅ |
| 测试报告（报告台账） | `report_inventory.build_report_inventory` 只读聚合（[report_inventory.py](backend/apps/report_generator/report_inventory.py#L22-L153)） | ✅ |
| BUG 管理（问题单台账） | `BugTicket` + `record_task_bugs` 从任务失败草稿 upsert（[api.py](backend/apps/bug_manager/api.py#L23-L31)、[extract.py](backend/apps/bug_manager/extract.py#L30-L57)） | ✅ |

### 2.2 边（5/6 完整成立）

| 图上的边 | 代码事实 | 判定 |
|---|---|---|
| 模型配置 → AI 助手「提供聊天模型」 | 助手外键引用 `AIModelConfig`；发布强校验 `model_kind == "chat"`（[api.py](backend/apps/ai_assistant/api.py#L571-L588)） | ✅ |
| AI 助手 → 工作流「提供 Agent 名片」 | 工作流只存名片编号；发布要求名片已发布并冻结其运行内容（[api.py](backend/apps/ai_assistant/api.py#L604-L635)） | ✅ |
| 用例管理 → 任务清单「提供用例」 | 仅 `ui_automation` 且 `case_source=platform` 时编译用例；本地 YAML 来源绕过（[views.py](backend/apps/task_list/views.py#L127-L160)） | ✅（条件成立） |
| 工作流 → 任务清单「提供已发布工作流」 | 任务创建拒绝未发布工作流；下拉只列已发布（[views.py](backend/apps/task_list/views.py#L127-L160)、[api.py](backend/apps/task_list/api.py#L691-L718)） | ✅ |
| 任务清单 → 测试报告「可视化呈现」 | 终态任务写 `report_run/report_name`，报告台账只读读取 | ✅ |
| 任务清单 → BUG 管理「识别并汇总 BUG」 | 收口时 `_record_bug_safely` 调用 `record_task_bugs`（[api.py](backend/apps/task_list/api.py#L525-L531)） | ✅ |

### 2.3 卡片断言（6 成立 / 1 部分 / 1 不成立）

| 图上的断言 | 代码事实 | 判定 |
|---|---|---|
| 模型配置是平台模型目录、运营维护；助手只读接口取连接参数 | 目录唯一表；写接口 operator-only；助手侧 `GET /api/ai/model-options/` 只读（[views_drf.py](backend/apps/ai_assistant/views_drf.py#L48-L55)） | ✅ |
| Agent 配置已折叠进助手：提示词、类型、模型都在助手表单 | 工作区已删 `role_id`/`AIRole`（迁移 0094）；编辑表单含提示词/类型/模型（[AssistantEditor.vue](frontend/src/modules/ai-assistant/components/AssistantEditor.vue#L25-L29)、[L143-L158](frontend/src/modules/ai-assistant/components/AssistantEditor.vue#L143-L158)） | ✅（工作区；HEAD 尚未包含） |
| AI 助手持有 Agent 字段，单一智能体，面向对话与单一问题 | 助手对话只跑一个 AgentScope agent；SOP 不读对话栏 | ✅ |
| 工作流多智能体编排，绑定执行/验收；只定义与发布，不在卡片上创建任务 | 卡片动作只有「配置」+ 草稿「发布」，任务创建只在 `/tasks`（[SopWorkflowSection.vue](frontend/src/modules/ai-assistant/components/SopWorkflowSection.vue#L103-L113)） | ⚠️ 部分（team 绑定是队长/成员，见 §3.4） |
| 两者都走发布：发布时冻结提示词、工具与模型元数据 | 助手版本完整冻结；工作流 SOP/goal 冻结两侧；**team 版本没有 leader/members**（[api.py](backend/apps/ai_assistant/api.py#L619-L635)） | ❌（team） |
| 任务清单负责新建、选择已发布工作流、分派执行、保留台账与收口 | 提交强校验 `release_state == "published"`；写 `workflow_id`/`release_version`；收口落终态 | ✅ |
| 测试报告只读聚合 sop 与对话两类来源 | 只读读 `Task` + `AIAssistantMessage`，无写入口 | ✅（命名见 §3.4） |
| BUG 管理从失败步骤抽取草稿，汇总成问题单 | 工作流类任务从 `failed_steps` 抽；需求拆解/用例编写用任务级原因（[extract.py](backend/apps/bug_manager/extract.py#L169-L207)） | ✅（措辞偏窄） |

---

## 三、发现

### 3.1 P0 — team 工作流「发布成功、执行必失败」

**证据链（静态可证）**：

1. `publish_workflow` 只把 `executor` / `verifier` 写进版本 `payload`；team 分支只做名片发布校验，没有写 `leader` / `members`（[api.py](backend/apps/ai_assistant/api.py#L604-L641)）。
2. `resolve_sop_workflow` 一旦发现该工作流有发布版本，就返回 `_resolved_from_release`；后者只还原 `executor` / `verifier` / `version`（[api.py](backend/apps/ai_assistant/api.py#L277-L304)）。
3. team 任务创建后走 `_finish_team`，第 384 行直接取 `resolved["members"]`（[task_runner.py](backend/apps/task_list/task_runner.py#L378-L392)），此时必为 `KeyError: 'members'`。
4. 任务创建要求工作流已发布（[views.py](backend/apps/task_list/views.py#L133-L134)），所以 team 任务一定是在「已有发布版本」的前提下开跑，绕不开这条路径。

**复现**（临时用例，已跑）：

```text
resolved = {'executor': {}, 'verifier': {}, 'version': 1}
AssertionError: assert 'leader' in {'executor': {}, 'verifier': {}, 'version': 1}
```

**影响**：

- 图上「工作流 → 任务清单：提供已发布工作流」对 team 只是“能提交”，实际开跑即失败；
- 图上的「两者都走发布：发布时冻结提示词、工具与模型元数据」对 team 不成立——版本里没有队长/成员的提示词、工具与模型；
- 失败会落入 BUG 台账（需求拆解未形成模块），报错原因是 `'members'`，掩盖真实缺陷。

**修复方向**（未实施）：

- `publish_workflow` 的 team 分支写入 `leader` 与 `members`（含 `description` 和每张名片的运行内容）；
- `_resolved_from_release` 按编排返回 team 形状，并像执行/验收侧一样刷新运行名；
- 补一条「team 发布 → 建任务 → 解析绑定」的回归用例（现有 [test_sop_workflows.py](tests/ai_assistant/api/test_sop_workflows.py#L201-L238) 只测发布校验，不测执行）；
- 同步 `assistant-release` 规格，明确 team 版本必须含队长与成员。

### 3.2 P1 — 交付物与候选规格/回执脱节

| 事实 | 证据 |
|---|---|
| 当前 HTML 与交付回执不一致 | 回执记录 `826071` 字节、sha `c728…`；当前 HTML `838321` 字节、sha `0819…`（[delivery.json](dev_docs/ARCH_PRD/arch-agent业务关系图.delivery.json)） |
| 候选规格还是旧版 | `.archify/.../candidate.json` 仍有 8 个节点（含 `aconf`「Agent 配置」）、`cases→flow` 边、`role_id` 卡片；当前 HTML 是 7 节点、`cases→task`、Agent 折叠进助手（[candidate.json](.archify/architecture-agent-business-20261130-1300/candidate.json#L36-L48)） |
| 同源架构材料仍写旧模型 | `arch-hub.data.json` 的「Agent 配置」节点与「运营模块提供 Agent 与模型配置」文案（[L1138](dev_docs/ARCH_PRD/arch-hub.data.json#L1138)、[L1178](dev_docs/ARCH_PRD/arch-hub.data.json#L1178)）；`agent-chain.json`/`agent-map.json` 的 `aconf`；`ARCH-助手数据链路.spec.json` 的 `role_id` 描述（[L235-L264](dev_docs/ARCH_PRD/ARCH-助手数据链路.spec.json#L235-L264)） |

**风险**：如果按 `.archify` 候选重新 deliver，HTML 会回退成旧拓扑（重新出现「Agent 配置」与 `role_id`），与当前代码相矛盾。

### 3.3 P1 — 规格之间对工作流卡动作的表述冲突

- `openspec/specs/assistant-bound-sop/spec.md` 第 150、175-177 行要求工作流卡有「配置」「任务」两个动作，且 MUST NOT 有第三个动作；
- `openspec/specs/ai-assistant-card/spec.md` 第 242-262 行要求工作流卡只有「配置」，草稿加「发布」，MUST NOT 出现任务入口；
- 代码与当前图站在后者一边（[SopWorkflowSection.vue](frontend/src/modules/ai-assistant/components/SopWorkflowSection.vue#L103-L113)）。

这是规格库内部的口径冲突，不是代码没按图开发；但会让「按规格验收」和「按图验收」得出相反结论，建议清理旧规格。

### 3.4 P2 — 口径级偏差（不影响主链路）

1. **team 绑定被写成「执行/验收」**：图上卡片说「绑定执行 / 验收助手」，但 team 是「队长 + 至少两名成员」（[sop_workflows.py](backend/apps/ai_assistant/services/sop_workflows.py#L171-L186)）。建议改为「按编排绑定执行/验收，或队长/成员」。
2. **用例边是条件边**：只有 `ui_automation` 且选择「平台用例」时才走 `case_manager`；本地 YAML 来源不经过用例管理（[TaskCreateDialog.vue](frontend/src/modules/task-list/components/TaskCreateDialog.vue#L224-L248)）。
3. **报告「sop」桶实际含 goal/team**：`_fetch_sop_candidates` 没有按 `task_kind` 过滤，所有有 `report_run/report_name` 的终态任务都进 `source="sop"`（[report_inventory.py](backend/apps/report_generator/report_inventory.py#L96-L129)）；前端 Tab 仍叫「SOP」。
4. **「密钥」是环境变量名**：`api_key_env` 存的是变量名，不是密钥明文；发布版本也只带变量名（符合规格「不含密钥明文」），图上的「密钥」是简写。

---

## 四、建议（按优先级）

1. **先修 P0**：补齐 team 发布快照与解析，补一条端到端回归；这是唯一会让用户“点了发布、建了任务、必然失败”的缺口。
2. **重生成候选规格/回执**：以当前 HTML 的 scene 为准更新 `.archify/.../candidate.json` 并重新 deliver，避免下次构建回退到 `role_id` 旧模型。
3. **同步同源架构材料**：`arch-hub.data.json`、`agent-map.json`、`agent-chain.json`、`ARCH-助手数据链路.spec.json` 统一改为「Agent 字段在助手内、模型配置在 model_config」。
4. **清理规格冲突**：把 `assistant-bound-sop` 里「工作流卡必须有任务按钮」的旧要求删掉或标注被 `ai-assistant-card` 取代。
5. **口径微调**：图的 team 绑定措辞、用例边标注「可选来源」、报告桶改名（可选）。

---

## 五、核查证据与复现

```text
# 1) 节点/边/卡片：从 HTML 内嵌 scene 提取
dev_docs/ARCH_PRD/ARCH-AGENT业务关系图.html  (source-evidence L5200；nodes L5283+；edges L5259+；cards L5599+)

# 2) 关键代码
backend/apps/ai_assistant/api.py                  publish_workflow / _resolved_from_release
backend/apps/task_list/views.py                   发布校验 / 版本钉住
backend/apps/task_list/task_runner.py             _finish_team
backend/apps/report_generator/report_inventory.py 只读聚合
backend/apps/bug_manager/{api,extract}.py         失败草稿 → 问题单

# 3) team 发布快照复现（临时用例，不提交）
.\.venv\Scripts\python.exe -m pytest -c tests/pytest.ini temps/test_team_release_probe.py -o norecursedirs= -p no:cacheprovider
# 结果：FAILED，resolved = {'executor': {}, 'verifier': {}, 'version': 1}

# 4) 交付物一致性
Get-FileHash dev_docs/ARCH_PRD/ARCH-AGENT业务关系图.html -Algorithm SHA256
# 0819…（回执记录 c728…），字节 838321（回执记录 826071）
```

> 备注：工作区当前有大量未提交改动（`git status` 可见 `ai_assistant` 的模型/服务/迁移改动）。本报告按工作区代码判断；若按 HEAD `04231047` 判断，图的「Agent 配置折叠」尚未提交，差异会更大。
