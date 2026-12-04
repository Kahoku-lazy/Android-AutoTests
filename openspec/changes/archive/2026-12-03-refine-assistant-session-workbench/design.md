## Context

会话台已具备 sessions/assistant_id/历史回放；本批只调整交互与布局，并修一个空会话 404。删除复用 `/threads/{id}/delete/`，重命名复用 `PATCH /threads/{id}/`。

## Decisions

- **删除而非关闭**：右上角垃圾桶图标，确认后 `deleteThread`；不再调用 `close/`。
- **重命名**：标题双击进入输入，Enter/blur 保存，Esc 取消；走 `renameThread`。
- **模型切换下沉**：切换器与输入区同一行，右侧；菜单向上展开；选中行淡青填充 `color-mix(teal 16%)`。
- **会话栏收起**：本地 `railCollapsed`，收起后聊天区占满，顶部保留展开按钮。
- **报告入口上移**：左栏「新建对话」上方；删除头部报告按钮。
- **统一高度**：输入区、上传、发送、模型切换均 36px；输入框为基准。
- **空会话 404**：`_visible_thread` 仅在 `assistant_id` 非空时校验助手可见性。

## 风险

- 删除不可恢复；确认框写清。
- 收起状态不持久化；刷新后展开。
- 模型切换在输入区，菜单可能被工作台 `overflow:hidden` 裁切；通过向上展开与 z-index 规避。
