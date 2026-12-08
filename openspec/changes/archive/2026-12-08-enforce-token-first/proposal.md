## Why

前端「令牌先行」目前只兑现了颜色、字号与字重：软口径（间距、尺寸、行高、字距、描边宽度、z-index）仍有 448 处字面量散在 68 个文件，门禁完全看不到这类值，也没有「只降不增」的基线，新代码写一处字面量零成本。同时 11 个模块令牌文件用同名同值重写了 382 条平台令牌，使「改一次平台值」要同步动 11 个文件；`motion.css`、`cards.css` 等非令牌层还藏着裸色与几何真值，属于门禁盲区。

## What Changes

- **结构收口（A）**：删除 361 条模块令牌文件中与平台同值的重写，保留 21 条真实皮肤覆盖（`dashboard` 白卡及其派生别名、`ops-console` 直角白底、`backdrop` 彩笔改色）；清理 43 处 `var(--x, 旧值)` 回退值、4 处存量裸色、`motion.css` 已死的 `.wb-btn--sunset` 块（5 条裸色）；`device-pool` 图标渐变的 2 个色值收进模块令牌；`cards.css` 与 `sketched-kit.css` 的几何真值改为令牌引用。**BREAKING**：模块令牌由「自持全部真值」改为「只覆盖差异值」，平台令牌变化将传导到原本同值的 10 个模块。
- **刻度补齐（B）**：`tokens.css` 增加间距 2 / 6 / 10 / 12 / 14 px、行高 1 / 1.2 / 1.3 / 1.55、字距 6 档、描边宽度 1 / 1.5 / 2 px，z-index 复用现有档位；把可映射到上述刻度的字面量机械替换为 `var()`，审计口径的字面量总数由 448 降到约 327。
- **门禁（D）**：新增软口径字面量计数基线（按文件、只降不增，超过基线即失败）；禁止非令牌层的自定义属性声明携带颜色或 px 真值；`.ts` / `.js` 色值扫描并配图表白名单；把现有 4 处存量裸色由提示升级为阻断；提供基线更新入口并同步 lint 文档与 `frontend/AGENTS.md` 的现状描述。

## 关联文档

无关联 PRD。来源为 2026-12-07 前端令牌先行现状审计（结论与测算见审计报告），本变更只做令牌层收口、刻度补齐与门禁建设，不改业务行为、接口与页面结构；等值替换不改变渲染结果。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `frontend-l0-design-tokens`: 模块令牌的「自持全部同值真值」改为「只覆盖差异值」；新增软口径字面量与 `.ts` 色值的门禁约束；字面量例外清单移除已令牌化的 `device-pool` 常量文件。

## Impact

- 前端样式：`shared/styles/tokens.css`、`shared/styles/tokens/*.css`（11 个）、`shared/styles/{cards,sketched-kit,motion}.css`、`shared/components/**`、`modules/**` 约 60 个样式文件。
- 门禁与测试：`frontend/tests/check-style-gates.mjs`、新增 `frontend/tests/style-literal-baseline.json`、`frontend/tests/token-values.json`；复用 `npm run lint:styles`，不新增 CI job。
- 脚本：`modules/device-pool/constants.ts`（图标渐变改令牌引用）。
- 文档：`.agents/lint/frontend-style.md`、`frontend/AGENTS.md` §5。
- 并行变更：`add-frontend-controls-pool`（未实现）同样要扩 `check-style-gates.mjs` 批 7 并改 `controls.css`；`rework-ops-controls-shared` 已改 `controls.css` 与 `tokens.css`。合并时按段保留，门禁以本变更的基线为准。
