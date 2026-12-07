## Decisions

- 复用 `limit` 是否出现区分响应：无 `limit` 数组，旧调用不受影响；有 `limit` 返回对象。
- 服务端取 `limit+1` 判断 `has_more`，不额外 count。
- 前端首屏 50；追加 offset=已加载数量；周期刷新按已加载数量取前 N 条，保留分页位置。
- 搜索时自然重置 offset 0；空结果不新建。
