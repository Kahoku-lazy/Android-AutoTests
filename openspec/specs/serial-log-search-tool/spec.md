# serial-log-search-tool Specification

## Purpose

让 AI 助手能用「按 SKU / 端口 + 时间区间 + 正则」的只读工具查看平台采集到的串口日志：只取命中内容与统计，不把全文灌给模型；同时如实告知当前还能查到多早的日志，避免把「数据已轮转」误判成「当时没打日志」。

## Requirements

### Requirement: 技能勾选才装配日志工具

系统 SHALL 提供一个平台技能 `serial-log-analysis`，其工具声明指向串口日志工具域。AI 助手 MUST 仅在新建或编辑时勾选了该技能才获得这两个日志工具；未勾选时 MUST NOT 出现任何日志工具。该工具域 MUST NOT 出现在助手编辑器的「工具域」下拉中，MUST NOT 装配进任务规划 / 执行 / 验收角色。

#### Scenario: 勾选技能后工具可用

- **WHEN** 运营或作者新建助手并在「技能」中勾选 `serial-log-analysis`
- **THEN** 该助手会话装配了 `list_serial_logs` 与 `search_serial_log` 两个只读工具

#### Scenario: 未勾选技能则无日志工具

- **WHEN** 助手配置中未勾选 `serial-log-analysis`
- **THEN** 该助手会话不含任何串口日志工具

#### Scenario: 不进工具域下拉、不进任务角色

- **WHEN** 打开助手编辑器的「工具域」下拉，或检查任务规划 / 执行 / 验收角色的工具子集
- **THEN** 均不出现串口日志工具域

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

### Requirement: 时间写法与解析不猜

工具 SHALL 接受以下时间写法：`YYYY-MM-DD HH:MM:SS,mmm`、`YYYY-MM-DD HH:MM:SS.mmm`、`YYYY-MM-DD HH:MM:SS`、`YYYY/MM/DD HH:MM:SS`（斜杠分隔）、`YYYY-MM-DD` / `YYYY/MM/DD`（仅日期）、`HH:MM:SS` / `HH:MM:SS.mmm`（仅时刻，按当天）、以及相对写法 `-30m` / `-2h` / `-3d`。仅到秒 MUST 等价于该秒的 `.000`；`start` 仅给日期 MUST 解析为当天 `00:00:00,000`，`end` 仅给日期 MUST 解析为当天 `23:59:59,999`（含当天整天）。仅给时刻 MUST 按当天解析并回显完整时间。解析失败 MUST 返回 `conclusion` 为 `bad_time` 的可读结论并说明期望格式，MUST NOT 用当前时间或其它日期顶替。时间轴 MUST 为日志落盘时间（本机时区 +08:00），MUST NOT 使用日志消息体内设备自报的时间。

#### Scenario: 日期区间含结束当天整天

- **WHEN** 调用 `start="2026/11/10", end="2026/11/11"`
- **THEN** 解析为 `2026-11-10 00:00:00,000 ~ 2026-11-11 23:59:59,999`

#### Scenario: 仅时刻按当天解析

- **WHEN** 调用 `start="16:34:05"`
- **THEN** 解析为当天 `16:34:05,000` 并在返回里回显完整日期时间

#### Scenario: 非法时间返回可读错误

- **WHEN** 调用 `start="昨天下午"`
- **THEN** 返回 `conclusion` 为 `bad_time`，说明支持的格式，不抛异常

#### Scenario: 相对写法按当前时刻回推

- **WHEN** 调用 `start="-2h"` 且当前为 `2026-11-10 18:00:00`
- **THEN** 解析为 `2026-11-10 16:00:00,000`

#### Scenario: 使用落盘时间而非消息体内时间

- **WHEN** 某行落盘时间为 `2026-11-10 16:34:05,000`，消息体文本里另带 `[2026-10-13 16:34:05]`
- **THEN** 该行按落盘时间参与区间匹配

### Requirement: 三种返回模式

工具 SHALL 支持 `mode` 取 `lines` / `count` / `stats`：`lines` 返回命中行原文并按时间倒序（最新在上），同一毫秒且同一来源的行合并为一条（文本以换行连接，不丢行）；`count` 不返回原文，只返回命中总数、首末命中时间与按固定粒度分桶的计数；`stats` 不返回全部原文，返回将数字、十六进制、时间戳归一化后聚类的模板频次 Top N 与每条模板的一条样本。未知 `mode` MUST 返回可读错误而不默认成任一模式。

#### Scenario: lines 模式倒序且同刻合并

- **WHEN** 区间内存在不同毫秒的命中行，且同一毫秒有两行命中
- **THEN** 返回列表按时间倒序，同一毫秒的两行合并为一条、文本用换行连接

#### Scenario: count 模式只给统计

- **WHEN** 调用 `mode="count"` 且区间内有 120 条命中
- **THEN** 返回命中总数 120、首末命中时间与分桶计数，不包含命中原文列表

#### Scenario: stats 模式识别心跳噪声

- **WHEN** 区间内 99% 的行是同一条心跳（仅数字不同）
- **THEN** 返回的模板 Top 列表中该模板只出现一条，并带其出现次数与一条样本

#### Scenario: 未知 mode 报错

- **WHEN** 调用 `mode="average"`
- **THEN** 返回可读结论说明合法取值，不默认成 lines

### Requirement: 输出与扫描有硬上限

系统 MUST 将返回的命中行数限制在 `limit` 内（上限 200），超出时 MUST 在结果中标记 `truncated` 并给出「加 pattern / 缩小范围」的提示；扫描行数超过 `max_scan_lines` 时 MUST 同样截断并标记。当查询区间跨度大于 1 天且未给 `pattern` 时，`lines` 模式 MUST 拒绝并返回 `conclusion` 为 `range_too_wide`，要求先给 `pattern`，或先用 `mode` 为 `count` / `stats` 探路。

#### Scenario: 命中超过上限被截断

- **WHEN** 区间内命中 500 行且 `limit=50`
- **THEN** 只返回 50 行，`matched` 为 500、`returned` 为 50、`truncated` 为真并带提示

#### Scenario: 宽区间无正则拒绝

- **WHEN** 调用 `start="2026/11/01", end="2026/11/05"` 且未给 `pattern`、`mode="lines"`
- **THEN** 返回 `conclusion` 为 `range_too_wide`，不返回行

#### Scenario: 宽区间用 count 或 stats 放行

- **WHEN** 同样的 4 天区间改传 `mode="count"`
- **THEN** 允许执行并返回命中统计

#### Scenario: 扫描行数上限截断

- **WHEN** 本次扫描超过 `max_scan_lines`
- **THEN** 停止扫描并在结果中标记截断，说明未扫完

### Requirement: 噪声黑名单排除

工具 SHALL 支持 `exclude` 正则参数；命中 `exclude` 的行 MUST NOT 计入命中也 MUST NOT 出现在返回的原文中。

#### Scenario: 排掉心跳后只剩真实日志

- **WHEN** 调用时传 `exclude="ram free heap"`
- **THEN** 心跳行不出现在结果中，命中数只统计剩余命中

### Requirement: 覆盖边界如实报告

当查询区间早于该端口日志仍保留的最早时间时，工具 MUST 返回 `conclusion` 为 `no_coverage`，并在结果中给出该端口实际可用的覆盖起止时间与提示，MUST NOT 返回「无日志」；当查询区间与覆盖区间部分重叠时，MUST 查询可用部分并在提示中说明只覆盖到哪段。跨轮转备份的日志 MUST 一并纳入检索，MUST NOT 跳过备份文件；区间被轮转边界劈开时 MUST 如实说明。

#### Scenario: 区间整体早于保留窗口

- **WHEN** 查询 `2026/10/13 ~ 2026/10/15`，而该端口实际覆盖 `2026-10-26 03:25:36 ~ 2026-11-11 11:31:05`
- **THEN** 返回 `no_coverage` 与实际覆盖窗口，不返回「无日志」

#### Scenario: 区间部分重叠

- **WHEN** 查询 `2026-10-20 ~ 2026-10-28`，而覆盖从 `2026-10-26` 开始
- **THEN** 查询 10-26 至 10-28 的部分，并在提示中说明 10-26 之前没有保留

#### Scenario: 轮转备份可查

- **WHEN** 查询区间落在轮转备份文件（`.1` / `.2` / `.3`）覆盖的时间段
- **THEN** 能检索到该时段的命中行

#### Scenario: 同 SKU 不同端口不互相顶替

- **WHEN** 查询 SKU H6810 且命中只出现在其它 SKU 的文件中
- **THEN** H6810 的结果不包含该行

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
