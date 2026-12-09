## MODIFIED Requirements

### Requirement: Task list app owns the task domain

系统 SHALL 提供 Django App `apps.task_list`，拥有 `Task`、`TaskAttachment`、`TaskEvent`、`TaskMedia` 四个模型，分别使用 `task_tasks`、`task_attachments`、`task_events`、`task_media` 表。`Task` MUST NOT 再指向已删除的 `AIAgent`。`apps.ai_assistant` MUST NOT 再定义任务、附件、任务事件、任务媒体或任务用量模型。`task_usage_hourly` MUST NOT 再存在。

历史迁移 MUST 通过重命名既有 `ai_tasks`、`ai_task_attachments`、`ai_task_events`、`ai_task_media`、`ai_usage_hourly` 完成，MUST NOT 丢失任何行、外键关系或自增序列。该历史迁移 MUST 可回滚到旧表名。本次删除 `task_usage_hourly` 的新迁移不改变这条历史迁移的语义。

#### Scenario: Existing task rows survive the table rename

- **WHEN** 迁移前数据库中存在任务、附件、事件、媒体与小时用量行
- **THEN** 表名迁移后这些行分别出现在 `task_tasks`、`task_attachments`、`task_events`、`task_media`、`task_usage_hourly`，行数与关联关系不变

#### Scenario: AI assistant no longer owns task models

- **WHEN** 检查 `apps.ai_assistant` 的模型
- **THEN** 其中不存在任务、附件、任务事件或任务媒体模型

#### Scenario: 小时用量表已删除

- **WHEN** 迁移完成后检查数据库
- **THEN** 不存在 `task_usage_hourly`
- **AND** 任务费用仍可从用量账本读回

## REMOVED Requirements

### Requirement: AI assistant keeps only assistant and route configuration

**Reason**: `AIAgent` 已删除，助手配置不再由该模型承载。本条把已不存在的模型写成必留，和现行代码冲突。
**Migration**: 助手、工作流与发布版本继续由 `ai_assistant` 现有模型提供。任务创建只提交 `workflow_id`。
