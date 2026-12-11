## 1. 还原报告页签

- [x] 1.1 把三层折叠结构抽成 `viewer/ReportTree.vue`（`openPhases` / `openRoles` / `StepCard` 一起搬，DOM 与类名不变），`index.vue` 只挂组件
- [x] 1.2 还原 `StepCard.vue`、`index.style.css` 的折叠态规则与 `shared/styles/cards.css` 的 `.card--step`
- [x] 1.3 回归：`report-viewer.spec.ts` 保留「折叠 → 展开角色 → 出工具卡」用例

## 2. 新增截图页签

- [x] 2.1 页签集合变成 报告 / 截图 / 概览 / 阶段 / 事件流 / 原始记录；切到截图页签时按需拉报告正文
- [x] 2.2 `viewer/frames.ts`：动作取它前面那张干净截图（`adb_screenshot`，没有才退 `adb_screenshot_grid`）；tap 出归一化点、swipe 出起终点
- [x] 2.3 `viewer/ReportFrames.vue` + `FrameCard.vue`：子目标列、执行/验收列、截图墙（6/4/3/2 列），格子只有截图 + 意图
- [x] 2.4 `viewer/FrameDetail.vue`：点开截图看大图 + 标注 + 工具/意图/输出/Think（验收为断言/结论），Esc、遮罩、关闭键三种关闭
- [x] 2.5 标注开关与 IntersectionObserver 懒加载

## 3. 测试与门禁

- [x] 3.1 `tests/report-generator`：30 passed（报告折叠、截图页签帧墙、点开详情、frames 纯函数、事件流翻页）
- [x] 3.2 `npm run typecheck`、`npm run lint:styles`、`npm run lint:lines`、eslint、prettier 通过
- [x] 3.3 真实页面：报告页签折叠如旧；截图页签三列与标注；点开截图出详情
- [x] 3.4 `python -m run check` 34/34
