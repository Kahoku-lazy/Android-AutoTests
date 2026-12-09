# device-lock-actor Specification

## Purpose

设备锁定的操作者只取当前登录身份，忽略请求体里的用户编号，保证锁定与解锁记录始终对应真实登录人，不会被伪造的请求体冒名。

## Requirements

### Requirement: 设备锁的操作者取登录身份

系统 MUST 以当前登录用户作为设备锁定与解锁的操作者。请求体中的 `user_id` MUST 被忽略，MUST NOT 覆盖登录身份。未登录请求 MUST NOT 写入锁定记录。

#### Scenario: 请求体指定别人时仍记当前用户

- **WHEN** 已登录用户锁定一台设备，且请求体携带另一个用户的 `user_id`
- **THEN** 锁定记录的操作者是当前登录用户
- **AND** 请求体中的用户编号不出现在锁定记录中

#### Scenario: 未登录不能锁定

- **WHEN** 请求没有有效登录身份
- **THEN** 系统返回 401
- **AND** 不新增锁定记录
