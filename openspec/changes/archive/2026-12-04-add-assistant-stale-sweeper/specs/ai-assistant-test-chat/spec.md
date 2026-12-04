## ADDED Requirements

### Requirement: 失联运行态周期清扫

服务进程 MUST 在启动后周期清扫心跳超时的 `running` 会话，MUST NOT 只依赖用户打开详情时判定。清扫 MUST 幂等，多进程同时执行 MUST NOT 重复改写。测试环境 MUST NOT 启动该后台线程。

#### Scenario: 无人访问也能收口

- **WHEN** 某会话进入 `running` 后进程失联，用户不再打开它
- **THEN** 下一次周期清扫将其标记为 `interrupted`

#### Scenario: 测试环境不启动

- **WHEN** 测试进程启动 Django
- **THEN** 不启动周期清扫线程
- **AND** 测试数据不受后台任务影响
