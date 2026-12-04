## Decisions

- 直接用消息附件里的 `thumb`（上传时生成的 JPEG base64），不新增接口。
- 用 `el-image` 的 `lazy` 与 `preview-src-list`，滚动接近时再渲染、点击预览。
- 文档仍走文件名 chip，避免把文档图标当图片。
- 缩略图尺寸固定 96×96，按现有卡片语言描边。

## 风险

- `thumb` 仍随消息 JSON 传输；懒渲染只减少解码与首屏绘制，真正按需传输需要后续签名 URL。
