## ADDED Requirements

### Requirement: 发布结果只回报编号与版本

发布助手 MUST 只返回该助手的编号与新生成的版本号。响应 MUST NOT 包含密钥内容，也 MUST NOT 包含恒为假、无人消费的占位字段（例如曾经的 `has_secret`）。密钥安全 MUST 由「版本里只保存环境变量名、不保存密钥明文」保证，MUST NOT 依赖发布响应上的布尔标记。

#### Scenario: 发布成功只回编号与版本

- **WHEN** 作者发布一张草稿名片
- **THEN** 响应只含 `assistant_id` 与 `version`
- **AND** 响应中没有 `has_secret` 或任何密钥相关字段

#### Scenario: 版本里只有环境变量名

- **WHEN** 读取刚生成的发布版本
- **THEN** `payload` 的密钥相关字段只有 `api_key_env`
- **AND** `payload` 中不存在 `api_key`、`secret` 等明文键
