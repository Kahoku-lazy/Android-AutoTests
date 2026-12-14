## Context

`npm run test:surfaces` 在干净基线上有 5 条失败：`report-viewer` 与四个报告页签。两条独立原因：

1. 清单过期：`surfaces.manifest.json` 还登记「阶段 / 事件流 / 原始记录」，而报告查看页现在只有「概览 / 截图 / 报告」。
2. 数据依赖：这些子页都要先点一行 `tr.is-report-document` 打开报告查看器；报告台账被清空（或新环境无报告）时没有这一行，条目必然失败。

另外 `fonts.css` 把 `lemi-naipao-latin.woff2`（实为 TrueType）写成 `format("woff2")`，`frontend-l4-data-surface` 仍保留一份代码里不存在的「表头 20px 例外页」。

## Goals / Non-Goals

**Goals**

- `test:surfaces` 在无报告数据的环境也稳定通过，且失败语义不再混乱（缺数据 = 跳过，缺页面 = 失败）。
- 字体登记与文件实际格式一致。
- 规格里不再有与代码不符的例外清单。

**Non-Goals**

- 不补报告页的自动化造数（需要真跑任务，成本高）。
- 不改报告查看页的页签与视觉。
- 不重写字体文件（只改登记格式）。

## Decisions

### D1 用 `requiresData` 显式声明「依赖真实数据」，而不是硬 `skip`

清单里给四个报告子页加 `requiresData: true`；检查器在打开目标（`tr.is-report-document`）不存在时记为 skipped 并继续。相比 `skip: true` 的好处：有数据的环境照样跑这三页的纸底/字号断言，只有真缺数据时才跳过，且跳过条数会打在汇总行里。

### D2 页签名以代码为准

`report-generator/viewer/index.vue` 的页签是「概览 / 截图 / 报告」，清单按它改；不再保留已删除的页签条目。

### D3 例外清单直接作废

`/ops/users`、`/ops/model-configs` 从未实现 20px 表头，保留例外只会被误当契约。改为「统一 16px、模块不得覆写」，与 `frontend-blue-white-theme` 的表头 16/400 口径一致。

### D4 孤儿令牌直接删

`--tracking-widest` 在显示列浮层去掉大写与字距后已无消费者；素材库只登记在用值，删掉可减少噪声，删除不影响任何 `var()` 引用。

## Risks / Trade-offs

- **跳过掩盖问题**：若选择器被改名，`requiresData` 会把「选择器坏了」当成「没数据」跳过。缓解：`requiresData` 只给报告页用，且跳过条数进汇总行，保持在 1 位数内可见。
- **字体格式改动**：只改 `format()` 提示，浏览器按实际文件解析，视觉不变；改完跑 `lint:fonts` 与页面实测。

## Migration Plan

测试资产与登记文件改动，无数据迁移；回滚为单文件 revert。

## Open Questions

无。
