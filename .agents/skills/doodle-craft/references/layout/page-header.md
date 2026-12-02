# 页头 `WorkbenchHeader` `.wb-header`

页面最顶的一横条：左边一个微倾的 40×40 彩色图标块 + 32px 粗标题（下面可挂一行灰副标题），右边是动作按钮组，底边压一道 2.5px 墨线。一个页面只有一个页头。

## 结构

- `header.wb-header` › `.wb-header__row` › `.brand`（`.brand-mark` 图标块 + `.brand-title` 标题 + `.brand-sub` 副标题）+ `.header-actions`
- `.brand` 在左、动作区被 `margin-left: auto` 推到右端
- 返回与面包屑**不在**页头里：它们放 `.doc-body` 顶部（见 [breadcrumbs.md](breadcrumbs.md)）

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 高度 | `min-height: 86px`（与侧栏品牌区底边对齐） |
| 内边距 | `8px 24px` |
| 底色 | `#f3efe2`（与纸面同色） |
| 下边框 | `2.5px solid #1e1e24` |
| 定位 | `position: relative` + `z-index: 10`，`flex-shrink: 0` |
| 图标块尺寸 | `40px × 40px` |
| 图标块圆角 | `8px 16px 6px 14px` |
| 图标块描边 | `2.5px solid #1e1e24` |
| 图标块倾角 | `-2deg` |
| 图标块默认底 | `linear-gradient(135deg, #89cff0, #60a5fa)`，由 `iconGradient` 注入覆盖 |
| 标题 | `32px` / `700` / `#1e1e24` / `rotate(-0.5deg)` / 单行省略 |
| 副标题 | `16px` / `#6b6b74` / 单行省略 |
| 动作区 | `margin-left: auto` + `flex-wrap: wrap` |

## 样式

```css
.wb-header {
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-height: 86px;
  box-sizing: border-box;
  padding: 8px 24px;
  background: #f3efe2;
  border-bottom: 2.5px solid #1e1e24;
  flex-shrink: 0;
  position: relative;
  z-index: 10;
}
.wb-header__row {
  display: flex;
  align-items: center;
  width: 100%;
  min-width: 0;
}
.brand {
  display: flex;
  align-items: center;
  min-width: 0;
}
.brand-mark {
  width: 40px;
  height: 40px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border-radius: 8px 16px 6px 14px;
  border: 2.5px solid #1e1e24;
  background: linear-gradient(135deg, #89cff0, #60a5fa);
  transform: rotate(-2deg);
}
.brand-title {
  margin: 0;
  font-family: "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
  font-size: 32px;
  font-weight: 700;
  color: #1e1e24;
  transform: rotate(-0.5deg);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.brand-sub {
  font-size: 16px;
  color: #6b6b74;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.header-actions {
  margin-left: auto;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
}
```

## 变体 / 状态

- **有副标题 / 无副标题**：`.brand-sub` 可省略，标题仍单行省略
- **图标块底色**：默认天蓝渐变，由 `iconGradient` 注入换成别的笔色渐变，几何与倾角不变
- **动作区放不下**：`flex-wrap: wrap` 换行，由 `min-height` 增高把正文下推
- **长标题**：单行 `ellipsis`，不换行、不挤动作区

## 约束

- 一个页面只有一个页头；返回与面包屑放 `.doc-body` 顶部，不放页头
- 动作区**不许溢出压正文**：换行靠 `min-height` 撑高，不靠绝对定位叠内容
- 按钮语义色必须保留（primary / success / danger / 主题变体各自底色），**不得**把页头按钮压成统一白底
- 与侧栏品牌区共用 86px 基线；改高度要两边一起改，否则顶边错位
- `.brand-mark` / `.brand-title` 在侧栏里是另一套尺寸（见 [sidebar.md](sidebar.md)），同一套类名各自带作用域声明
