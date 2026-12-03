# bug-manager

改这个模块时会碰到别的模块，代码里看不出的边界：

- 关联任务只显示编号。不链到已下线的 `/tasks/:id`。
- 有报告才打开。报告读取复用 `task-list/api/tasks.ts` 的 `fetchTaskReport`，不在本模块另拼地址。
- 不在页面里重新解析任务 `result`。分类、步骤、摘要都用本模块已有字段。
