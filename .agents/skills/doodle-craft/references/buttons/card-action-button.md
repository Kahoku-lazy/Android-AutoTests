# 卡片虚线动作键 `.assistant-card__action`

一句话：身份卡底部那两枚小动作键——`30px` 高、`1.5px` 虚线墨框、纸色微渐变底，静息轻得像铅笔框，hover 才浮出一层身份色浅影。

## 结构

- `.assistant-card__actions`（动作行：横向 `flex`、居中、可换行、`gap: 8px`、`margin-top: 4px`）› 2 枚 `button.assistant-card__action`（每枚从三支渐变变体里取一支配色）
- 每枚按钮只有文字，不放图标块、不挂徽标；一个动作一个变体类：`--config` / `--chat` / `--publish`
- 变体类只改 `background`，框、字、圆角、尺寸全部继承基类
- 身份色不从按钮自身写死，走调用方传入的 `var(--assistant-marker, #1f7a6a)`（默认深青绿 `#1f7a6a`）

## 尺寸与取值

| 维度 | 取值 |
|---|---|
| 高度 / 内边距 | `min-height: 30px` / `padding: 0 8px` |
| 圆角 / 边框 | 圆角 `2px`；框 `1.5px dashed #1e1e24` |
| 字号 / 字重 | `12px` / `800` |
| 动作行 | `gap: 8px` · `margin-top: 4px` · `flex-wrap: wrap` · 居中 |
| 默认态 | 底 `transparent` · 字 `#1e1e24`（三支变体各自盖渐变底） |
| hover | `transform: translate(-1px, -1px)` + 影 `2px 2px 0 0 var(--assistant-marker, #1f7a6a)` |
| active | 不另设一档：`:active` 仍匹配 hover 外观（位移 `translate(-1px, -1px)` + 同一条 `2px 2px` 浅影） |
| 焦点 `:focus-visible` | `outline: 2px solid #f7c948` + `outline-offset: 2px` |
| 减动效 | `prefers-reduced-motion: reduce` 下取消位移与过渡 |

## 样式

```css
.assistant-card__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
  margin-top: 4px;
}
.assistant-card__action {
  min-height: 30px;
  padding: 0 8px;
  border: 1.5px dashed #1e1e24;
  border-radius: 2px;
  background: transparent;
  color: #1e1e24;
  font-size: 12px;
  font-weight: 800;
  cursor: pointer;
}
.assistant-card__action:hover {
  transform: translate(-1px, -1px);
  box-shadow: 2px 2px 0 0 var(--assistant-marker, #1f7a6a);
}
.assistant-card__action--config {
  background: linear-gradient(
    180deg,
    color-mix(in srgb, #89cff0 20%, #f3efe2),
    color-mix(in srgb, #89cff0 5%, #f3efe2)
  );
}
.assistant-card__action--chat {
  background: linear-gradient(
    180deg,
    color-mix(in srgb, #6bcb77 20%, #f3efe2),
    color-mix(in srgb, #6bcb77 5%, #f3efe2)
  );
}
.assistant-card__action--publish {
  background: linear-gradient(
    180deg,
    color-mix(in srgb, #4ecdc4 20%, #f3efe2),
    color-mix(in srgb, #4ecdc4 5%, #f3efe2)
  );
}
.assistant-card__action:focus-visible {
  outline: 2px solid #f7c948;
  outline-offset: 2px;
}
@media (prefers-reduced-motion: reduce) {
  .assistant-card__action,
  .assistant-card__action:hover {
    transform: none;
    transition: none;
  }
}
```

## 变体

- `--config`（配置）：底 `linear-gradient(180deg, color-mix(in srgb, #89cff0 20%, #f3efe2), color-mix(in srgb, #89cff0 5%, #f3efe2))`——天蓝从 `20%` 淡到 `5%`
- `--chat`（对话）：同上两档比例，色相换绿 `#6bcb77`
- `--publish`（发布）：同上两档比例，色相换青 `#4ecdc4`
- 基类（无变体）：底 `transparent`，只留 `1.5px dashed #1e1e24` 虚线框与墨字
- hover 影变体：浅影色随身份色走 `var(--assistant-marker, #1f7a6a)`，同一张卡上所有动作共用一支身份色（不同卡片才换笔色）

## 约束

- 一张身份卡最多两枚动作键：动作多于两枚说明这张卡该换成带列表的卡片
- 卡片身份色只由调用方传入 `var(--assistant-marker, #1f7a6a)`，不许在动作键上写死色值
- 键盘焦点不许 `outline: none`；装饰性图钉 / 胶带与本按钮无关，不要混进动作行
- 静息态不许挂硬影：浅影只在 hover 出现，`2px 2px` 不再加档
- 虚线只属于这两枚动作键；卡片外框是 `2.5px dashed #1e1e24`，别把两者调成同一档，否则读成「卡里卡」
- 动作键只做动作语义（配置 / 对话 / 发布这类入口），不做纯展示标签；只读信息不上按钮
- 减动效环境下必须真的不动：位移与过渡一起关掉
