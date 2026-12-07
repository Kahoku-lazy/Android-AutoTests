## Decisions

- 搜索走服务端 `q`，不做前端全量过滤；会话多时仍可扩展。
- 查询匹配 `title__icontains` 或 `AIAssistant.display_name__icontains`。
- 前端 250ms 防抖；搜索期间空结果不触发 `createSession`。
- 5 秒列表轮询沿用当前关键词，不会把搜索结果刷回全量。
- 分页暂未做，先解决查找；列表分页单独迭代。
