# 弹窗与抽屉 `el-dialog` / `el-drawer`

遮罩之上唯一的那层浮层框：暖纸底 + 细描边 + 四角不对称圆角 + 右下 4px 墨色硬影，识别点就是「框浮在纸面上、影子是硬的」。`el-dialog` 与 `el-drawer` 共用一套皮肤，同源同值。

## 结构

- 遮罩 → 浮层框（圆角 + 描边 + 底色 + 硬影）→ 标题 → 内容 → 底部动作
- 浮层框自身只负责皮肤；标题排版与内边距不覆盖，走 Element Plus 出厂值
- 底部动作区按内容形态另配：表单型见 [form-dialog.md](form-dialog.md)，确认型见 [confirm-message-box.md](confirm-message-box.md)
- 皮肤只在浮层框这一处声明，不给某个模块另补私有皮肤

## 尺寸与取值

| 维度 | 取值 |
|------|------|
| 圆角 | `6px 10px 6px 10px` |
| 描边 | `1px solid #c9cacc` |
| 背景 | `#f7f3e8` |
| 阴影 | `4px 4px 0 0 #1e1e24` |
| 字体族 | `"App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif` |
| 标题排版 / 内边距 | 不覆盖（走 Element Plus 默认） |
| 内容宽度（表单形态） | 单列，宽度 ≤ `520px` |

## 样式

```css
.el-dialog,
.el-drawer {
  border: 1px solid #c9cacc;
  border-radius: 6px 10px 6px 10px;
  background: #f7f3e8;
  box-shadow: 4px 4px 0 0 #1e1e24;
  font-family: "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
}
```

## 变体 / 状态

- **形态两支**：居中弹窗 `el-dialog` / 侧滑抽屉 `el-drawer`，皮肤同值，不分开声明
- **关闭行为两支**：含可编辑输入 → 点遮罩不关闭（`:close-on-click-modal="false"`）；纯预览 → 保持默认（点遮罩关闭）
- **状态重置支**：持本地状态、且每次打开都要回到初值的，用 `destroy-on-close`
- **挂载位置两支**：默认不提层；挂在带 `transform` 的容器内必须提层
- 表单形态的字段顺序、控件框与动作排布见 [form-dialog.md](form-dialog.md)；不可逆操作的二次确认见 [confirm-message-box.md](confirm-message-box.md)

## 约束

- 含可编辑输入的弹层必须 `:close-on-click-modal="false"`；纯预览保持默认
- 持本地状态且每次打开要重置的用 `destroy-on-close`
- 挂载点是否 `append-to-body` 由**容器**决定：挂在带 `transform` 的容器内（便签卡、倾斜卡）必须提层，否则遮罩被困在局部容器里；其余情况不提层
- 提层的代价是丢掉作用域内自定义属性——需要身份色的表单弹窗，先把该色声明在弹窗自己身上、或去掉祖先的 `transform`，再决定提不提层
- 弹窗内容**不设内部滚动**；表单弹窗单列、宽度 ≤ `520px`
- 禁自建遮罩；禁浏览器原生弹窗（`window.confirm` / `alert`）
- 皮肤只此一处，模块不另写覆盖
