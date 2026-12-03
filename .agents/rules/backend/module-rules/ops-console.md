# ops-console

改这个模块时会碰到别的模块，代码里看不出的边界：

- 本 App 没有自有账号表。账号读写只经 `accounts.api` 的 `set_user_active`、`set_user_password`、`set_operator`、`purge_users`。
- 不在本 App 直接 `user.save()`、`user.delete()` 或 `groups.add()`。可以读 `auth.User` 做列表展示，不 import `accounts` 的 views、serializers 或 jwt_auth。
- 操作者是不是运营，只用 `shared.users.is_operator` 与 `is_superuser`。目标账号在不在运营组，只由 `ops_console.api` 读取 `OPERATOR_GROUP`；这处不把超管算成运营。不在 View、Serializer 或其他 App 再写组查询。
- 不能停用、重置或注销自己，也不能动超级管理员。运营不能被停用或注销，但超级管理员可以授予或取消其运营身份。
- `purge_users` 只删账号行。不删项目、任务、缺陷、设备锁，也不按 `created_by` 清扫别的业务表。
- 密码只在响应里出现一次。日志与数据库不落明文，日志只记操作人与目标。
