## Why

消息里的图片附件目前只显示文件名，用户看不到图；多图长会话还会一次性渲染所有缩略图，增加首屏解码压力。

## What Changes

- 消息附件中的图片显示 96×96 缩略图，点击可看大图；文档仍显示文件名。
- 缩略图使用 `el-image` 的 `lazy` 与预览能力，滚动到附近才渲染。
- 复用上传时已生成的 `thumb`，不改后端字段。

## Capabilities

### Modified Capabilities

- `ai-assistant-test-chat`: 消息图片附件缩略图与懒渲染。
