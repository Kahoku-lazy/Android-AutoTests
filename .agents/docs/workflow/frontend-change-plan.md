# 前端方案设计流程

需求方要先看方案、先不改代码时走这条。产出一份自包含 HTML（方案 + 可点原型）和一张关键帧截图，放在 `temps/`。人点头之前不碰 `frontend/`。

## 1. 加载技能

先加载 `frontend-change-plan`（怎么写方案）和 `doodle-craft`（长什么样）。视觉以 `frontend/src/shared/styles/tokens.css` 和实际组件为准，不凭技能里的示意色。

## 2. 核对事实

从代码读出四件事，读不到就停：

1. 页面在哪：`frontend/src/router.ts` 和对应模块的根元素。
2. 要改的控件实际用的是哪个组件。
3. `frontend/src/shared/components/` 里有没有能复用的。
4. `openspec/changes/archive/` 和 `openspec/specs/` 里是不是已经做过。做过就写进方案，不重复开单。

## 3. 写方案

- 现状问题最多三条，每条都要能指到代码或截图。
- 给 2–3 个形态不同的变体，写明推荐哪一个、为什么，以及什么情况下用另一个。
- 颜色只写令牌名（`--c-*` / `--ink` / `--paper`），不把原型里的示意色说成规范。

## 4. 做原型并截图验收

复制 `frontend-change-plan` 的模板到 `temps/<topic>-proto.html`，按技能的章节顺序填。写完用无头浏览器截一张 `temps/<topic>.png`，打开图片确认：控件画出来了、选中态可分、没有塌陷、白缝或文字溢出。

用 `git status --porcelain frontend` 确认这次没有改到前端代码。

## 5. 交付，通过后再开工

回复先给结论：推荐哪个、为什么。附上截图，并列出需要对方决定的点。

对方点头之后才走 OpenSpec：`openspec-propose` → `openspec-apply-change` → `openspec-archive-change`。方案里的范围和优先级直接作为 change 的输入。
