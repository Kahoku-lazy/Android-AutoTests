## Decisions

- 用 `django.core.signing.Signer` 对 `thread:attachment:expires` 签名，按小时取整，URL 在一小时内稳定，避免轮询导致图片重载。
- 签名放在 query，`<img>` 可直接请求；不用 JWT query，避免泄露长期凭证。
- 消息行 `inline_thumb=False`；上传响应仍内联，保证输入区立即显示。
- 缩略图接口 `AllowAny`，只认签名 + 绑定 + 有效期。
