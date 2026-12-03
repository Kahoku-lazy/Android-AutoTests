# ae-harness

改这个包时会碰到别的包，代码里看不出的边界：

- 本包是原语层。不定义平台角色、不保存提示词、不保存具体流程。平台角色一律在 `backend_bridge` 装配。
- 不 import `backend_bridge`、`device`、`uart_log`、`vision`、`eval`，也不 import `apps.*` 或 `django.*`。
- `assistant/` 的控制台入口已删除。`backend` 与 `backend_bridge` 不得 import 该目录，也不得用 `subprocess` 调它。不在这里新增可运行脚本。
- `workflow/` 只提供 SOP、goal、team 抽象。不建角色、不挂工具、不把步骤写死。报告路径与渲染口径由调用方决定。
- `agents/` 只经 `create_agent` 造角色。别处不直接 `Agent(...)`。角色只有名称、模型、系统提示词；工具、记忆和能力型中间件不进 `create_agent`。
- `middleware/` 只放只读观测、同动作重试、提前中止三类。能力型中间件不从这里加。预算与取消必须分别抛 `BudgetExceeded`、`RunCancelled`，调用方才能把中止和失败分开。
- `tools/` 只提供函数工具。自带配置、向量库或索引的模块不放这里。业务侧经域门面取工具，不直接 import 工具实现绑到角色。
- `knowledge/` 不 import 本包其他子包，本包其他子包也不 import 它。平台可以局部可选导入做只读检索；本模块不反向依赖平台。评测通过前不挂到角色上。
- `event/` 只写本地记录与报告。不写数据库，不依赖后端事件类型。用量只记密钥环境变量名，不记密钥明文；缓存 token 已含在输入里，不另加一次。
