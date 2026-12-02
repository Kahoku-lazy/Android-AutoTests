# 字体素材规则

> 层级：根 `AGENTS.md` → `frontend/AGENTS.md`「前端规则 / 1. 主题素材」→ **本文件**。

## 1. 唯一存放路径

`frontend/public/fonts/` 是项目字体的唯一存放路径，所有字体相关素材都必须放在这里。

校验：`npm run lint:fonts` 扫 `frontend/` 下全部 `*.woff2/.woff/.ttf/.otf`，只要不在 `public/fonts/` 内即阻断。

## 2. 唯一登记文件

平台使用的字体必须登记在 `frontend/public/fonts/fonts.css`（`@font-face` 的 `font-family` 即授权名单）；UI 代码只能通过 `font-family: var(--app-font*)` 引用，写任何字面量族名都视为擅自引入新字体。

字体名只准出现在三个文件：`public/fonts/fonts.css`（登记）、`src/shared/styles/tokens.css`（栈与系统回退）、`src/shared/helpers/chartFont.ts`（ECharts 无法读 CSS 变量）；允许文件清单与系统回退名登记在 `public/fonts/font-registry.json`。

校验：`npm run fonts:staged`（提交前，只查 `git diff --cached` 的新增行）与 `npm run lint:fonts`（全量，`predev` / `prebuild` 自动跑）—— 命中即阻断，并给出「改哪个令牌 / 到哪登记」的建议。提交钩子用 `npm run hooks:install` 安装；`python -m run check --only font-rules` 走仓库统一门禁。

## 3. 别名与资产的对应

校验：`fonts.css` 每条 `@font-face` 的 `url()` 必须指向 `public/fonts/` 下真实存在的文件，缺一即阻断。

| 登记别名 | 实际字体 | 资产位置 |
|---|---|---|
| `App Sans` | HarmonyOS Sans SC 鸿蒙黑体（400 / 600 / 700） | `fonts/harmonyos-sans/` |
| `App Brand` | Ziku FeiYang 字酷飞扬（400） | `fonts/ziku-feiyang/` |
| `App Hand` | 乐米小奶泡体（拉丁 / 数字 / 符号）+ 乐米拾光手札体（中文） | `fonts/lemi/` |
| `App Num` | Cabin Sketch（700） | `fonts/cabin-sketch/` |

## 边界与范围

以下内容**不在**本门禁覆盖内：

- `.git/hooks/` 不进版本库：克隆后必须各自跑一次 `npm run hooks:install`，否则提交前那道不生效（构建兜底仍有效）
- `engines/ae_harness/event/render.py` 的报告字体：由 `tests/arch/unit/test_report_render_blocks.py` 单独守着，未并入本门禁
- `frontend/index.html`：不扫（当前无字体声明）
- 第三方 CSS 与 `node_modules` / `dist`
- 运行时行为：字体文件 404、动态拼接的族名、`document.fonts.add()`
- `font:` 简写（如 `font: 16px/1.5 "Arial"`）
