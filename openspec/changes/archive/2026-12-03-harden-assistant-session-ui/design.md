## Decisions

- 草稿与待发附件存 `Record<threadId, ...>`，用 watcher 持续写回；切换前再显式保存一次。
- `pollVersion` 防旧轮询；`selectionEpoch` 防切走再切回后旧上翻页写入。
- 上翻前记录 `scrollHeight - scrollTop`，合并后 `nextTick` 恢复。
- 草稿只存内存，不落 localStorage；刷新页面不保留，避免跨设备串草稿。

## 风险

- 内存 Map 随会话数增长；当前量级可接受，后续可加 LRU。
- 附件对象绑定旧线程，切回可继续发送；删除会话时同步删除本地条目。
