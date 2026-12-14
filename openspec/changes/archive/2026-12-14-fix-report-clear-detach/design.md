## Context

`ReportClearAPIView` 现在的顺序是「先扫磁盘（`artifacts.clear_reports()`）→ 只对扫掉的目录解绑」。`clear_reports()` 的判据是目录名匹配 `^\d{8}_\d{6}(_\d+)?$`：

- 智能体报告目录树是 `logs/agents/assistants/<assistant>/<thread>/<report>`，其中 `<thread>` 是十六进制（如 `157c2db626710012`），第三级 `<report>` 才是运行戳；实测这些目录早已为空或两层结构，`base.glob("*/*/*")` 拿不到任何条目。
- 结果 `removed` 为空 → 两个 `detach_*` 都没被调用 → `AIAssistantMessage.report_id` 留着 → 台账（由消息派生）继续显示 40 行。

## Goals / Non-Goals

**Goals**

- 「清空」以台账为准逐条解绑，产物缺失也视为已清理，点一次必然清空。
- 失败可重试：只有真正删不掉的条目保留定位。

**Non-Goals**

- 不改删除单条的接口语义与归属反查规则。
- 不改前端文案与交互。
- 不动 `artifacts` 的目录命名判据（孤儿清扫继续只认运行目录）。

## Decisions

### D1 台账驱动而不是磁盘驱动

新增两个只读 helper 暴露台账里的定位：`ai_assistant.api.report_locator_triples()`（`assistant/thread/report` 去重）与 `task_list.api.report_locator_pairs()`（`run/stem` 去重）。清空按这两个列表逐条删产物、逐条解绑，不再从磁盘反推。

### D2 产物缺失 = 成功

`delete_agent_report()` / `delete_sop_report()` 本身对不存在的路径是 no-op，所以「缺失」天然走成功分支；只有 `OSError` 才保留定位并计 `failed`。这与既有用例「文件占用时保留定位可重试」一致。

### D3 孤儿目录清扫保留但不参与解绑

`artifacts.clear_reports()` 仍在清空开始时调用一次，用于清掉没有台账记录的残留运行目录；它的返回值只用于日志，不参与 `deleted` / `failed` 统计，避免「清扫失败导致台账留行」的旧耦合。

## Risks / Trade-offs

- **`report_locator_pairs()` 需要扫任务表**：按 `result` 非空取 `id/result`，任务量大时是一次全表读。清空是低频手工动作，可接受；若后续变慢，改为只扫 `result LIKE '%report_run%'`。
- 台账被清空后，产物文件若仍在（本次未发生）会成为孤儿目录，下次清空时被清扫逻辑删除。

## Migration Plan

改动集中在后端三个文件，无数据迁移。回滚：`git revert` 三个文件即可恢复旧行为（旧行为会把「产物缺失」的报告永远留在台账）。

## Open Questions

无。
