## ADDED Requirements

### Requirement: 消息图片缩略图按需加载

消息中的图片附件 MUST 返回短时签名 URL，MUST NOT 在消息 JSON 内联 base64 缩略图；上传响应 MAY 保留内联缩略图供输入区预览。缩略图接口 MUST 校验签名、会话与附件绑定及有效期，MUST NOT 要求 JWT 头。会话台 MUST 优先使用签名 URL，缺失时回落内联缩略图。

#### Scenario: 图片消息按需加载

- **WHEN** 会话加载带图片附件的消息
- **THEN** 消息只带 `thumb_url`
- **AND** 图片进入视口时才请求缩略图接口

#### Scenario: 签名失效

- **WHEN** 缩略图 URL 过期或签名被篡改
- **THEN** 接口返回 401
- **AND** 不返回图片内容
