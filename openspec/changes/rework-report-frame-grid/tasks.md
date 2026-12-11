## 1. 数据与几何（纯函数）

- [x] 1.1 `viewer/frames.ts`：`buildPhaseFrames` 按「块内动作 → 前一张干净截图」配对，`adb_screenshot_grid` 仅作兜底；`GenerateStructuredOutput` 不算执行帧
- [x] 1.2 `frameMark` / `frameOutput`：tap → 归一化点；swipe → 起终点；输出文案「点 (0.5, 0.25)」「滑 (0.2, 0.8) → (0.2, 0.3)」「键 home」
- [x] 1.3 `tests/report-generator/p0/frames.spec.ts`：标注几何、配对、兜底截图、验收断言 6 条断言全绿

## 2. 组件

- [x] 2.1 `viewer/FrameCard.vue`：IntersectionObserver 懒加载（不可用时立即加载）、SVG 标注层、四行文案、ControlChip 记工具名
- [x] 2.2 `viewer/ReportFrames.vue`：三列（子目标 240px / 执行·验收 160px / 网格 1fr），默认选第一个有执行帧的子目标；标注开关；图例
- [x] 2.3 `viewer/index.vue`：报告页签换成一行的 `<ReportFrames>`，删掉折叠状态与 `StepCard`/`OrdinalMark` 引用
- [x] 2.4 删除 `viewer/StepCard.vue` 与其样式；`index.style.css` 清掉 17 条 `.rv-phase/.rv-role/.rv-text/.rv-caret` 规则；`shared/styles/cards.css` 删掉 `.card--step`

## 3. 测试与门禁

- [x] 3.1 `tests/report-generator`：30 passed（含重写的 4 条 viewer 用例）
- [x] 3.2 `npm run typecheck`、`npm run lint:styles`（批 8、未引用样式）、eslint、prettier 通过
- [x] 3.3 真实页面（1680px，run `20261210_160051`）：5 个子目标、首个选中；执行 2 / 验收 1；标注点可见；关标注后 0 个标记；**滚动前只有 1 次媒体请求**（懒加载生效）
- [x] 3.4 `python -m run check` 34/34
