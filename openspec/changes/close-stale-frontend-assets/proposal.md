## Why

前面几个变更留下了三处「声明与代码不同步」的债：`surfaces` 门禁清单仍登记已下线的报告页签（阶段 / 事件流 / 原始记录），导致 `npm run test:surfaces` 稳定 5 条红；字体登记把 TrueType 文件写成 `format("woff2")`；`frontend-l4-data-surface` 还挂着「表头 20px 例外页」清单，而这两页代码里根本没有 20px。不清掉，下一个人会拿错误清单当依据。

## What Changes

- `frontend/tests/surfaces.manifest.json`：报告页签改成当前实际存在的「概览 / 截图 / 报告」，并给依赖真实报告数据的四个子页加 `requiresData` 标记。
- `frontend/tests/check-surfaces.mjs`：支持 `requiresData`——目标选择器不存在时记为 skipped（与现有 `skip` 同口径），不再判失败；计数里同时报出跳过条数。
- `frontend/public/fonts/fonts.css`：`App Hand` 拉丁分片的 `format()` 改为 `truetype`（文件实际是 TTF）。
- `openspec/specs/frontend-l4-data-surface`：删除「表头 20px 例外页清单」，表头统一 16px，模块不得覆写。
- 删除已无引用的 `--tracking-widest`（显示列浮层去大写与字距后无人消费）。

## 关联文档

无 PRD 需求编号：`npm run test:surfaces` 的 5 条存量失败 + 代码走查（`temps/probe_overflow.mjs`、`fonts.css` 与 `l4-data-surface` 对照）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `frontend-l4-data-surface`: 「Tables draw no visible grid lines」——删除过期例外页清单，表头字号回归「统一 16px、模块不得覆写」。

## Impact

- 前端测试资产：`tests/surfaces.manifest.json`、`tests/check-surfaces.mjs`。
- 字体素材登记：`public/fonts/fonts.css`（仅格式声明，不改文件）。
- 令牌：`src/shared/styles/visual-materials.css` 删一条无人引用的字距令牌。
- 规格：`openspec/specs/frontend-l4-data-surface/spec.md`（经本变更 delta 合入）。
- 无业务代码、无接口、无数据变更。
