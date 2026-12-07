## Decisions

- 不新增 `thinking` 字段；消息已有 `report_id`，直接读该报告目录的 `stream.jsonl`，过滤 `t=thinking` 聚合。
- 只在助手消息读，用户消息返回空串；文件缺失返回空串，不影响消息。
- 前端用原生 `<details>` 折叠，默认关闭；文本用 `<pre>` 保留换行。
- 运行中的 `.msg-thinking` 保留实时展示；完成后由最终消息的 `details` 接替。
