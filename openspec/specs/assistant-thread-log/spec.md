# assistant-thread-log Specification

## Purpose
TBD - created by archiving change assistant-chat-time-and-log-card. Update Purpose after archive.

## Requirements
### Requirement: 日志列表的每一轮带时间
对话栏日志列表 MUST 为每一轮给出时间（时:分，跨日带月-日）。时间 MUST 来自该轮助手消息的创建时间；仅在该轮消息没有时间时才回落报告编号里的时间戳。列表中的每一轮 MUST 以独立卡片呈现，卡片 MUST 显示时间与一句话结果。进行中的一轮 MUST 显示仍在写入、MUST NOT 提供可打开的半份报告、MUST NOT 伪造时间。

#### Scenario: 已完成的一轮显示时间

- **WHEN** 用户打开某栏日志，其中有一轮已完成
- **THEN** 该轮卡片显示该轮时间（如 `11-16 17:45`）
- **AND** 该卡可以打开对应报告，新报告进入平台查看页，旧报告以归档方式打开

#### Scenario: 进行中的一轮没有时间

- **WHEN** 该栏有一轮仍在运行
- **THEN** 列表里出现一张标记为「还在写」的卡
- **AND** 该卡不可点击打开，也不显示时间

### Requirement: 每一轮写出 JSONL 与 HTML
助手对话的每一轮 MUST 通过事件流记录思考、工具调用、工具结果与最终文本。记录 MUST 落在 `logs/agents/assistants/<助手编号>/<对话栏>/<时间戳>/` 下，并同时写出一份 JSONL 与一份报告文档 `*.report.json`（schema `agent-report/1`）。JSONL MUST 是一行一个 JSON 对象。截图的 base64 MUST NOT 写入 JSONL，MUST NOT 内联进报告文档；截图 MUST 以媒体文件落在地目录并按需经接口加载。本层 MUST NOT 再写报告 HTML。页面 MUST NOT 接受调用方指定的其它根目录。

#### Scenario: 发送后产生一对日志

- **WHEN** 用户在某对话栏发送一句并等待该轮结束
- **THEN** 该栏目录下出现一个时间戳子目录
- **AND** 其中有一份 `.jsonl` 与一份 `.report.json`
- **AND** JSONL 中能找到该轮的工具调用或最终文本

#### Scenario: 取消后仍保留已写出的日志

- **WHEN** 用户在该轮进行中点击取消
- **THEN** 已写出的日志文件仍可在该栏日志列表中看到
- **AND** 该轮状态为用户取消

### Requirement: 对话栏只打开本栏的 HTML 报告
对话栏 MUST 提供日志入口，列出该栏各轮的时间与一句话结果。点开一轮 MUST 打开该轮报告：新报告 MUST 进入 `/reports/{run}/{name}` 打开报告视图（`run`、`name` 为路径参数），旧版 HTML 归档 MUST 沿一次性 ticket 通道以只读方式打开。MUST NOT 把磁盘绝对路径返回前端。进行中的一轮 MUST 显示仍在写入，MUST NOT 提供可打开的半份报告。读取 MUST 要求登录。请求路径越出该助手、该对话栏目录时 MUST 拒绝。

#### Scenario: 从对话栏打开完成的一轮

- **WHEN** 已登录用户打开某栏日志并选择一轮已完成的记录
- **THEN** 新报告在平台内渲染，旧报告以归档方式打开
- **AND** 响应中没有磁盘绝对路径

#### Scenario: 越权路径被拒绝

- **WHEN** 客户端请求的报告编号不属于该对话栏，或试图跳出该栏目录
- **THEN** 请求被拒绝
- **AND** 不返回其它栏或其它目录的文件

### Requirement: 取消与中断的轮次也必须出现在日志列表

每一轮只要已经开始记录，无论最终是完成、取消还是异常中断，日志列表 MUST 都能列出该轮并给出时间与一句话结果；已完成、取消或中断的轮次 MUST 可打开对应报告（若报告已生成）。系统 MUST NOT 因该轮没有正常完成而丢弃其 `report_id`。

#### Scenario: 取消轮可见

- **WHEN** 用户取消一轮且该轮已产生报告
- **THEN** 日志列表出现这一轮
- **AND** 标明已取消
- **AND** 点击可打开该轮报告

#### Scenario: 异常轮可见

- **WHEN** 一轮因执行异常结束且报告已落盘
- **THEN** 日志列表出现这一轮
- **AND** 标明失败或中断

#### Scenario: 未开始的轮次不伪造

- **WHEN** 用户只创建了对话栏但没有发送
- **THEN** 日志列表为空
- **AND** 不出现占位轮次
