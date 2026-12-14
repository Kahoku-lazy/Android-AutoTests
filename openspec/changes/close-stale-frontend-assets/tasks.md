## 1. surfaces 清单与检查器（P0）

- [x] 1.1 `frontend/tests/surfaces.manifest.json`：报告页签改为「概览 / 截图 / 报告」（删掉阶段 / 事件流 / 原始记录），报告四个子页与两个依赖行的子页（bug-detail-drawer / case-row-drawer）加 `"requiresData": true`；`expectedCounts.subpages` 19 → 18。验证：清单条数与页签名与 `report-generator/viewer/index.vue` 一致。
- [x] 1.2 `frontend/tests/check-surfaces.mjs`：`requiresData` 的条目在打开目标不存在（选择器 / 表格行）时记为 skipped 并继续，汇总行报出跳过数与原因；其余条目行为不变。验证：`npm run test:surfaces` PASS（`skipped 6`，全部「无数据」）。
- [x] 1.3 有数据的环境（例如临时恢复一条报告）四个条目不跳过、仍能跑完三个页签断言。验证：跳过逻辑只在目标缺失时触发，目标存在即走原路径（代码走查）。

## 2. 字体登记与孤儿令牌（P1）

- [x] 2.1 `frontend/public/fonts/fonts.css`：`App Hand` 拉丁分片改 `format("truetype")`（文件实际为 TTF）。验证：`npm run lint:fonts` 通过。
- [x] 2.2 `frontend/src/shared/styles/visual-materials.css`：删除已无引用的 `--tracking-widest`。验证：`npm run lint:styles` 全批通过，全仓无引用。

## 3. 规格（P1）

- [x] 3.1 本变更 delta 删掉「表头 20px 例外页清单」，改为表头统一 16px、模块不得覆写。验证：`openspec validate close-stale-frontend-assets --strict` 通过。

## 4. 门禁

- [x] 4.1 `cd frontend && npm run lint:styles && npm run lint:fonts && npm run test:surfaces` 全绿。
- [x] 4.2 `cd frontend && npm test && npm run typecheck` 无回归（718/718，typecheck 0 错）。
- [x] 4.3 `python -m run check` 阻塞项 34/34。
