## MODIFIED Requirements

### Requirement: 报告与用量落在平台目录

一次 SOP 运行 MUST 产出四类文件，全部落在 `logs/agents/backend_bridge/` 下的同一时间戳子目录，文件名带 SOP 角色名：过程日志 `.jsonl`、对齐记录 `.aligned.json`、原始事件流 `.raw.jsonl`、报告文档 `.report.json`；媒体 MUST 落在与记录同名的媒体目录。

报告 MUST 由对齐记录构建为报告文档（schema `agent-report/1`），页签与视觉契约 MUST 与单角色报告一致（口径见 `ae-harness-sop-report` 与 `report-document-viewer`）。本层 MUST NOT 渲染报告 HTML。

token 用量 MUST 整理成结构化数据交回调用方，由后端写入既有账本；本层 MUST NOT 直接写库。

#### Scenario: 报告与单角色同根

- **WHEN** 一次 SOP 运行结束
- **THEN** 报告文档位于 `logs/agents/backend_bridge/<时间戳>/` 下
- **AND** 文件名带 SOP 角色名

#### Scenario: 四类文件同目录同前缀

- **WHEN** 一次 SOP 运行结束
- **THEN** 该次运行目录里同时存在过程日志、对齐记录、原始事件流与报告文档
- **AND** 四个文件名共用同一时间戳前缀与 SOP 角色名

#### Scenario: 报告由对齐记录渲染

- **WHEN** 打开本次 SOP 运行的报告
- **THEN** 页签与单角色报告一致
- **AND** 报告内容与对齐记录逐段对应
- **AND** 运行目录里没有报告 HTML

#### Scenario: 用量不直接写库

- **WHEN** 一次 SOP 运行结束
- **THEN** 本层把 token 用量作为结构化数据交回调用方
- **AND** 本层没有写库调用

### Requirement: 运行中异常中断也产出报告

一次 SOP 运行在事件记录器建立之后、正常结束之前抛出异常时，若该异常不是用户取消、也不是预算超限这类运行中断，本层 MUST 为这次运行补齐收尾并写出报告文档。文档 MUST 包含中断前已经产生的回复与观测事件，MUST 在概览里以可读文案标注「运行中断」与中断原因，MUST NOT 把这次运行呈现为全部步骤通过。

报告定位 MUST 通过失败回调交回调用方。回调 MUST 在报告文档落盘之后、原异常重新抛出之前调用，MUST 只接收一次；原异常 MUST 保持类型不变地抛出，MUST NOT 被替换成新的异常类型。

用户取消与运行中断（含预算超限）MUST NOT 产出报告；事件记录器尚未建立就失败（设备校验、角色装配、YAML 读取等）时 MUST NOT 产出报告。

#### Scenario: 模型调用异常中断后仍有报告

- **WHEN** 一次已开始执行、已产生事件记录的 SOP 运行因模型返回 400 抛出异常
- **THEN** 该次运行目录出现一份报告文档，概览标注「运行中断」与中断原因
- **AND** 失败回调收到该报告定位，原异常继续向上抛出

#### Scenario: 报告含中断前的事件

- **WHEN** 运行在第二步执行期间中断，中断前已产生两轮回复与若干工具调用
- **THEN** 报告里能读到这两轮回复与工具调用记录
- **AND** 报告不出现「每一步都通过了」这类正常收尾文案

#### Scenario: 取消与运行中断不产报告

- **WHEN** 运行因用户关闭（取消异常）或预算超限中断
- **THEN** 该次运行目录不新增报告文档
- **AND** 失败回调不被调用

#### Scenario: 起跑前失败不产报告

- **WHEN** 设备离线导致运行在建立事件记录器之前就失败
- **THEN** 不产出报告，失败回调不被调用
