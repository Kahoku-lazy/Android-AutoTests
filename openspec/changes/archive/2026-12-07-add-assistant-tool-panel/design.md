## Decisions

- 复用 `report_id` 指向的 `stream.jsonl`，不新增字段。
- 读取时把同名 `start` 与后续结果合并为一条；未匹配结果也保留。
- 前端运行中用 `liveTools` 就地更新；完成后由消息 `tools` 面板接替。
- 使用原生 `<details>`，默认收起；文本用列表展示，状态用轻量文案区分。
