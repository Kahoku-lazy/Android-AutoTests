# 面包屑 `WorkbenchCrumbs` `.wb-crumbs`

子页正文最顶上的一行导航：左边一串「祖先链 + 当前项」（祖先可点、带青绿波浪下划线），右边一枚纸底硬影的返回芯片。它出现在页面内容层，不是页头的一部分。

## 结构

- `.wb-crumbs`（`aria-label="面包屑"`）› 返回芯片 `.wb-crumbs__back` + 列表 `.wb-crumbs__list`
- `.wb-crumbs__list` › 祖先项 `.wb-crumbs__link` / 分隔符 `.wb-crumbs__sep`（`／`）/ 当前项 `.wb-crumbs__here`
- 渲染位置：子页 `.doc-body` 的**顶部**；加载 / 错误 / 空 / 有数据各态都可见

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 返回芯片描边 | `2px solid #1e1e24` |
| 返回芯片底 / 圆角 | `#f7f3e8` / `2px 6px 2px 4px` |
| 返回芯片硬影 | `2px 2px 0 0 #1e1e24` |
| 返回芯片内距 / 最小高 | `2px 10px` / `min-height: 28px` |
| 返回芯片 hover | `translate(-1px, -1px)` |
| 返回芯片 active | `translate(1px, 1px)` + 硬影收窄 `1px 1px 0 0 #1e1e24` |
| 排版 | `16px` / `800` / 行高 `1.25` |
| 祖先链下划线 | 波浪 `#4ecdc4`，`text-underline-offset: 3px` |
| 当前项底纹 | 马克笔 `#ffd93d`（`72%` 混透明，下半 55% 起） |
| 分隔符 | `／`，`#96918c`，不透明度 `0.45` |
| 截断宽度 | 链接 `220px`、当前项 `260px` |
| 间距 | 容器 `gap: 8px`、列表 `gap: 4px` |

## 样式

```css
.wb-crumbs {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  width: 100%;
  min-width: 0;
}
.wb-crumbs__back {
  margin-left: auto;
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  min-height: 28px;
  padding: 2px 10px;
  border: 2px solid #1e1e24;
  border-radius: 2px 6px 2px 4px;
  background: #f7f3e8;
  box-shadow: 2px 2px 0 0 #1e1e24;
  color: #1e1e24;
  font-size: 16px;
  font-weight: 800;
  line-height: 1.25;
  cursor: pointer;
}
.wb-crumbs__back:hover {
  transform: translate(-1px, -1px);
}
.wb-crumbs__back:active {
  transform: translate(1px, 1px);
  box-shadow: 1px 1px 0 0 #1e1e24;
}
.wb-crumbs__list {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 4px;
  margin: 0;
  padding: 0;
  list-style: none;
  min-width: 0;
}
.wb-crumbs__sep {
  color: #96918c;
  font-weight: 700;
  opacity: 0.45;
}
.wb-crumbs__link {
  max-width: 220px;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  border: 0;
  padding: 0;
  background: transparent;
  color: #1e1e24;
  font-size: 16px;
  font-weight: 800;
  text-decoration-line: underline;
  text-decoration-style: wavy;
  text-decoration-color: #4ecdc4;
  text-underline-offset: 3px;
  cursor: pointer;
}
.wb-crumbs__here {
  max-width: 260px;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  color: #1e1e24;
  font-size: 16px;
  font-weight: 800;
  padding: 0 0.15em;
  background: linear-gradient(
    transparent 55%,
    color-mix(in srgb, #ffd93d 72%, transparent) 55%
  );
}
@media (prefers-reduced-motion: reduce) {
  .wb-crumbs__back:hover,
  .wb-crumbs__back:active {
    transform: none;
  }
}
```

## 变体 / 状态

- **返回芯片**：常态 / `hover` 左上抬 1px / `active` 下沉 1px 并收窄硬影
- **当前项**：不可点，`aria-current="page"`，马克笔底纹而不是下划线
- **祖先链**：可点，波浪下划线；**无祖先**（一级子页）时只剩返回芯片 + 当前项
- **数据态**：加载 / 错误 / 空 / 有数据各态都渲染，不因空态隐藏
- **props**：`items`（`[{label, to?}]`）/ `backTo` / `backLabel`（默认「返回」）
- **减动效**：`prefers-reduced-motion: reduce` 下返回芯片位移归零

## 约束

- 只放 `.doc-body` 顶部，**不得**放进 `.wb-header`
- **禁止**用正文里的 `.back-btn` 自建第二套回退导航
- 长文案必须截断（链接 `220px`、当前项 `260px`），不许把整行挤到换行多行
- 祖先链只有「可点」与「当前项」两种角色，不做第三种灰色不可点中间态
- 分隔符只是装饰，不参与点击；无障碍标签只挂容器 `aria-label="面包屑"`
