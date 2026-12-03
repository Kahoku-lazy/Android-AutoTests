# accounts

改这个模块时会碰到别的模块，代码里看不出的边界：

- access 与 refresh 共享同一个 `sid`。`sid` 只存在于令牌内部，不得出现在任何 API 响应里。
- 登出按 `sid` 作废整个会话。`RefreshView` 换发 access 时必须透传 `payload.get("sid")`；漏掉后，新令牌脱离会话，登出撤不掉它。
- 吊销记录 TTL 取 `JWT_REFRESH_TTL`。登出请求只带 1 小时的 access，同会话 refresh 仍有至多 7 天寿命；TTL 取短了，refresh 会在记录过期后恢复可用。
- 停用是账号档吊销，启用不删该行。令牌 `iat` 早于该行 `created_at`（含同一秒）才算作废；新登录因为 `iat` 更晚而放行。
- 吊销写入失败时登出返回 503，不得假装成功。校验侧读失败只记日志并放行，避免吊销库抖动把全员踢下线。
- 用户名唯一性只靠数据库约束。`create_user()` 用 savepoint 包住写入，把 `IntegrityError` 译成 409。校验层不做判重，写口不得把 `IntegrityError` 漏成 500。
