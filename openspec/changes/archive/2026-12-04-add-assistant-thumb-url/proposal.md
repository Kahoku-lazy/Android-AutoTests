## Why

图片缩略图目前以 base64 随消息 JSON 传输，懒渲染只省解码不省带宽。改成短时签名 URL，让图片按需加载，同时避免让 `<img>` 携带 JWT。

## What Changes

- 消息附件不再内联 `thumb`，改为 `thumb_url`。
- 新增 `GET .../attachments/{id}/thumb/?sig=`，HMAC 签名、1 小时有效，校验 thread/attachment。
- 上传响应仍保留内联 `thumb`，供输入区即时预览。
- 前端图片优先用 `thumb_url`，缺失时回落 base64。

## Capabilities

### Modified Capabilities

- `ai-assistant-test-chat`: 附件缩略图按需传输。
