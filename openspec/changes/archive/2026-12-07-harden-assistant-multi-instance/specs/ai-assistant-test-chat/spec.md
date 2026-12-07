## ADDED Requirements

### Requirement: 取消跨实例生效

取消请求 MUST 先把取消标记写入线程，再由运行实例的心跳在有限间隔内发现并取消本地令牌；MUST NOT 只依赖进程内令牌。已取消的轮次 MUST 保持 `cancelled`，MUST NOT 被随后完成的 `done` 覆盖。日志 ticket MUST 使用短时签名 token，MUST NOT 依赖单进程内存。

#### Scenario: 取消落到另一实例

- **WHEN** 取消请求由实例 A 处理、轮次运行在实例 B
- **THEN** A 写入取消标记
- **AND** B 的下一拍心跳取消本地令牌

#### Scenario: 完成后不覆盖取消

- **WHEN** 取消标记已写入，模型随后正常结束
- **THEN** 该轮最终状态仍是 `cancelled`

#### Scenario: ticket 跨实例

- **WHEN** 报告 ticket 在实例 A 签发、请求落到实例 B
- **THEN** B 能验证签名并打开报告
