## 1. 后端

- [x] 1.1 `attachment_row` 增加 `thumb_url`，消息行不内联 `thumb`。
- [x] 1.2 新增缩略图接口，校验签名、绑定与有效期。
- [x] 1.3 用例覆盖图片上传、消息 URL、签名访问与篡改 401。

## 2. 前端

- [x] 2.1 `ThreadAttachment` 增加 `thumb_url`，消息图片优先使用。
- [x] 2.2 保留 base64 回落，上传区行为不变。

## 3. 门禁

- [x] 3.1 后端测试 / ruff / format / check 通过。
- [x] 3.2 前端 typecheck / lint:styles / vitest / build 通过。
- [x] 3.3 `openspec validate` 通过。
