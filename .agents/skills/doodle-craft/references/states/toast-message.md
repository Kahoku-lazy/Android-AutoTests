# 消息条 `el-message`

操作受理后从顶部浮出来的一条小纸片：暖白底 + 墨框 + 不对称圆角 + 右下硬影。识别点是「一张纸片贴上来，看一眼就走」。

## 结构

- 浮层 → 状态图标（跟状态色）→ 正文 → 可选行动入口 `.el-message__action`
- 图标色按状态走：success `#6bcb77`、error `#b23838`、warning `#b2710c`
- 行动入口是**链接外观**，整条提示不承担按钮语义
- 位置与停留时长不覆盖，走组件默认（顶部居中、默认停留 `3000ms`）

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 底 | `#f3efe2`（暖白纸面） |
| 框 | `2.5px solid #1e1e24` |
| 圆角 | `4px 8px` |
| 影 | `3px 3px 0 0 #1e1e24`（硬影，与卡片同一套） |
| 内距 | `8px 16px` |
| 字体族 | `"App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif` |
| 正文字号 / 字重 | `20px` / `600` |
| 图标色 | success `#6bcb77` / error `#b23838` / warning `#b2710c` |
| 行动入口字色 / 字重 | `#1e1e24` / `800` |
| 行动入口下划线 | `underline wavy #c050d0` |
| 行动入口焦点环 | `2px` `#fcdc6b` |
| 位置 / 停留 | 不覆盖，走组件默认（顶部居中 / `3000ms`） |

## 样式

```css
.el-message {
  padding: 8px 16px;
  background: #f3efe2;
  border: 2.5px solid #1e1e24;
  border-radius: 4px 8px;
  box-shadow: 3px 3px 0 0 #1e1e24;
  font-family: "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
  font-size: 20px;
  font-weight: 600;
}

/* 行动入口：按钮语义，链接外观 */
.el-message__action {
  color: #1e1e24;
  font-weight: 800;
  text-decoration: underline wavy #c050d0;
}
.el-message__action:focus-visible {
  outline: 2px solid #fcdc6b;
}
```

## 变体 / 状态

- **success**：图标 `#6bcb77`，报「已受理 / 已创建」
- **error**：图标 `#b23838`，只报单次操作失败，不承担页面级错误
- **warning**：图标 `#b2710c`，报「已做但需留意」
- **带行动入口**：`.el-message__action`，墨字 + `underline wavy #c050d0` + `800`，焦点环 `2px` `#fcdc6b`
- **不带行动入口**：纯文案，到时自动消失
- **`el-alert`（另一支，内联）**：不覆盖皮肤，错误面色取红族（主色 `#b23838`、浅底 `#ffe9e8`）；只在需要一块**内联**告警时用

## 使用约束

- 只承担「操作已受理 / 已创建」一类**短反馈**，不承担错误态职责
- **不要用 `el-alert` 顶替错误态**：取数失败要的是带回重试的 [error-state.md](error-state.md)，`el-alert` 只在页面里需要一块内联告警时出现
- **不要把整条提示做成一个按钮**——那就分不出「读」和「点」了；要跳转就用 `.el-message__action`
- 原地异步不借消息条：弹窗 / 抽屉 / 面板内保存在途用 `v-loading`，表格加载走 `AppTable` 的 `loading`，完成后再用消息条报结果
- 消息条是浮层，不占布局位；不拿它替代页面里该有的空态、失败态提示
