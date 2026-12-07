## ADDED Requirements

### Requirement: 流式接口支持长轮询

流接口 MUST 接受 `wait` 参数并在无新行时挂起最多 20 秒；有新增行、线程结束或超时 MUST 立即返回。等待期间线程被删除 MUST 安全返回，MUST NOT 抛 500。默认 `wait=0` MUST 保持一次读取即返回。会话台 MUST 串行长轮询，MUST NOT 并发堆积请求；失败退避后重试。

#### Scenario: 有新行立即返回

- **WHEN** 前端带 `wait=10` 请求且期间产生文本增量
- **THEN** 接口立即返回新增行
- **AND** 前端马上发起下一次请求

#### Scenario: 无新行超时

- **WHEN** 10 秒内没有新行
- **THEN** 接口返回空 rows
- **AND** 前端继续下一次长轮询

#### Scenario: 等待中线程被删

- **WHEN** 等待期间会话被删除
- **THEN** 接口安全返回
- **AND** 前端停止该流
