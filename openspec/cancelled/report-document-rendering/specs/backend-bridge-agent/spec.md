## MODIFIED Requirements

### Requirement: 报告落在平台目录

报告 MUST 输出到 `仓库根/logs/agents/backend_bridge/`，每次运行一个独立子目录，文件名含时间戳与角色键。

报告 MUST 以报告文档 `*.report.json` 落盘，媒体落在同名 `*.report.media/` 目录；本层 MUST NOT 再写报告 HTML。

路径 MUST 只在一处定义，其它模块 MUST NOT 自行拼接该路径常量。

#### Scenario: 报告路径符合约定

- **WHEN** 一次运行结束
- **THEN** 报告文档位于 `logs/agents/backend_bridge/<时间戳>/` 下
- **AND** 同一次运行的 JSONL 与报告文档在同一子目录
- **AND** 该目录不出现报告 HTML

#### Scenario: 目录按需创建

- **WHEN** 目标目录不存在
- **THEN** 入口自动创建它，不抛异常
