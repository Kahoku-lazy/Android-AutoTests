## 1. 取消

- [x] 1.1 线程新增 `cancel_requested_at`，迁移 0099。
- [x] 1.2 取消原子写标记；发送时清零。
- [x] 1.3 心跳 5 秒检查标记并取消本地令牌。
- [x] 1.4 已完成但带取消标记的轮次保持 cancelled。
- [x] 1.5 用例覆盖跨实例标记唤醒与取消不被 done 覆盖。

## 2. ticket

- [x] 2.1 日志 ticket 改为 60 秒签名 token。
- [x] 2.2 现有 ticket 用例继续通过。

## 3. 门禁

- [x] 3.1 后端测试 / ruff / format / check / 迁移检查通过。
- [x] 3.2 `openspec validate` 通过。
