## ADDED Requirements

### Requirement: 日志目录参数与读取边界

两个工具 MUST 接受必填的 `directory` 参数，取值为相对仓库根目录的日志目录（技能约定为 `logs/serial_logs`）。`directory` MUST 是相对路径且解析后落在仓库 `logs/` 子树内；绝对路径、包含 `..` 的路径、解析后位于 `logs/` 之外的路径、不存在或不是目录的路径 MUST 被拒绝，返回 `conclusion` 为 `bad_directory` 的可读结论，MUST NOT 抛异常。日志目录名 MUST NOT 作为工具默认值硬编码，由调用方按技能约定传入。

#### Scenario: 正常目录可读

- **WHEN** 智能体传入 `directory="logs/serial_logs"` 且该目录存在
- **THEN** 两个工具按该目录执行

#### Scenario: 绝对路径被拒

- **WHEN** `directory` 为绝对路径（如 `C:/Windows` 或 `/tmp`）
- **THEN** 返回 `conclusion` 为 `bad_directory`，不读取任何文件

#### Scenario: 上跳路径被拒

- **WHEN** `directory="logs/.."` 或 `directory="logs/../../backend"`
- **THEN** 返回 `conclusion` 为 `bad_directory`，不读取任何文件

#### Scenario: logs 之外被拒

- **WHEN** `directory="backend"`
- **THEN** 返回 `conclusion` 为 `bad_directory`，不读取任何文件

#### Scenario: 目录不存在被拒

- **WHEN** `directory="logs/nope"` 且目录不存在
- **THEN** 返回 `conclusion` 为 `bad_directory`，不抛异常

#### Scenario: 未传目录被拒

- **WHEN** `directory=""`
- **THEN** 返回 `conclusion` 为 `bad_directory`，并提示传入日志目录

## MODIFIED Requirements

### Requirement: 列出串口日志来源与覆盖窗口

系统 SHALL 提供只读工具 `list_serial_logs(directory)`，按调用方给出的日志目录扫描匹配 `{SKU}_{port}.log` 及其轮转备份（`.1` / `.2` / `.3`）的本地文件，返回每个端口/SKU 组合的：端口、SKU、日志文件数、总字节、实际覆盖起止时间、最近写入时间。该工具 MUST NOT 返回或依赖来源（配置 / 自定义）、监听开关、是否正在监听等动态数据，MUST NOT 写库、MUST NOT 触发端口同步或 reconcile、MUST NOT 改变任何监听开关、MUST NOT 改动目录内文件。

#### Scenario: 默认返回已登记端口与覆盖范围

- **WHEN** 智能体调用 `list_serial_logs(directory="logs/serial_logs")`
- **THEN** 返回目录中各端口/SKU 的端口、SKU、文件数、总字节、覆盖起止时间与最近写入时间，结果不含来源或监听状态字段

#### Scenario: 没有日志文件时如实说明

- **WHEN** 目录存在但没有任何匹配 `{SKU}_{port}.log` 的文件
- **THEN** 返回空的来源列表，不报错

#### Scenario: 调用不写库也不触发同步

- **WHEN** 智能体调用 `list_serial_logs(directory="logs/serial_logs")`
- **THEN** 不产生数据库写入、不改变任何端口监听开关、目录内文件内容不变

#### Scenario: 同 SKU 多端口都在列表里

- **WHEN** `H6810_7005.log` 与 `H6810_7006.log` 同在目录中
- **THEN** 两个端口各自成行返回，不被合并

### Requirement: 按 SKU 或端口 + 时间区间检索

系统 SHALL 提供只读工具 `search_serial_log(directory, ...)`，`directory` 为必填日志目录；接受可选的 `sku` 与 `port`（至少给一个；两个都给时取交集），接受可选正则 `pattern`（`re.search` 语义，`ignore_case` 默认忽略大小写）、噪声黑名单 `exclude`、前后上下文 `context`（0–3）、返回上限 `limit`（1–200，默认 50）与扫描上限 `max_scan_lines`。返回 MUST 标明实际使用的 SKU 与端口、解析后的起止时间与时区、以及本次扫描覆盖的日志时间范围。文件归属 MUST 由该目录下的文件名 `{SKU}_{port}.log`（含轮转备份）解析，MUST NOT 查询数据库或平台接口；指定 SKU 时 MUST 只读该 SKU 的日志文件；同 SKU 多端口时 MUST 按时间合并结果并标注每条命中的端口。

#### Scenario: 按 SKU 与精确到秒的区间查命中

- **WHEN** 智能体调用 `search_serial_log(directory="logs/serial_logs", sku="H6810", start="16:34:05", end="16:34:10", pattern="switch")`
- **THEN** 只返回目录中 H6810 日志在该区间内命中 `switch` 的行，并回显解析后的完整起止时间

#### Scenario: 端口收窄同 SKU 的结果

- **WHEN** H6810 同时有 `H6810_7005.log` 与 `H6810_7006.log`，调用时传 `directory`、`sku="H6810"`、`port=7006`
- **THEN** 只返回 7006 端口的命中，不混入 7005

#### Scenario: 只按端口检索

- **WHEN** 调用时只传 `directory` 与 `port=7005` 不传 SKU
- **THEN** 工具按目录中该端口文件解析 SKU 并返回命中

#### Scenario: 端口未登记

- **WHEN** 调用时传入目录中不存在的端口
- **THEN** 返回可读结论与提示（`conclusion` 为未知来源类结论，行数为 0），不抛异常、不连接该端口

#### Scenario: 未给 SKU 也未给端口

- **WHEN** 调用时 `sku` 与 `port` 都为空
- **THEN** 返回可读错误结论并提示至少提供一个，不猜测目标

#### Scenario: 无命中

- **WHEN** 查询区间内有日志但没有任何行匹配 `pattern`
- **THEN** 返回 `conclusion` 为 `no_match`、命中数 0，并回显查询范围与覆盖范围

### Requirement: 只读且永不抛异常

两个工具 MUST 为只读工具：MUST NOT 打开或关闭任何端口的监听、MUST NOT 写库、MUST NOT 建立新连接、MUST NOT 改动日志文件、MUST NOT 持有写入锁或干预平台实时写入流程；只读取本地已落盘文件，按打开时文件大小快照、只认完整行，并容忍扫描期间文件被轮转或消失。任一失败路径（非法正则、非法时间、未知 SKU、未找到端口文件、目录非法、文件不可读等）MUST 以 `status` 为假的结论信封返回可读原因，MUST NOT 抛出异常中断对话。正则非法时 MUST 返回 `conclusion` 为 `bad_regex` 并说明正则错误。

#### Scenario: 端口未监听仍按已落盘内容查

- **WHEN** 平台未监听某端口（或工具不感知监听状态），但目录中已有该端口的日志文件
- **THEN** 仍按已落盘文件检索并返回结果，且不改变任何监听状态

#### Scenario: 非法正则返回可读错误

- **WHEN** `pattern="[unclosed"`
- **THEN** 返回 `conclusion` 为 `bad_regex` 与正则错误说明，不抛异常

#### Scenario: 未知 SKU 列出可用值

- **WHEN** `sku="NOSUCHSKU"`
- **THEN** 返回可读结论并列出当前目录中可用的 SKU，行数为 0

#### Scenario: 只读约束可验证

- **WHEN** 连续调用两个工具
- **THEN** 目录内日志文件的内容与结构均无变化，不产生任何写文件或数据库写入
