# serial-log

改这个模块时会碰到别的模块，代码里看不出的边界：

- 端口与关键词的新增、编辑、删除、监听开关只给超级管理员。页面用 `useAuthUser().isSuperuser` 传 `can-manage`；非超管只读。服务端 403 才是权限本身。
- 不把 `WifiPortPanel`、`LogKeywordPanel` 或它们的来源定义挪回 AI 工具箱。工具箱只保留「平台业务 / 自定义 Skill」两个来源。
- 不新增第二条采集链路。监听、文件格式与轮转在 `engines/uart_log` 与 `utils/logs`，本模块只消费。
