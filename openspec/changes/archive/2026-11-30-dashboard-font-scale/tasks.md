## 1. 档位变量

- [x] 1.1 `DashboardView.style.css` 的 `.dashboard-workbench` 里新增 `--dash-title/--dash-text/--dash-meta`，值分别取 `--app-size-xl/--app-size-lg/--app-size-md`；验证：`npm run lint:styles` 的「模块前缀声明值来源于 T0」通过。

## 2. 41 条字号按角色换档

- [x] 2.1 `DashboardView.style.css` 的 19 条：`.chapter-eyebrow`(meta)、`.chapter-title`(title)、`.chapter-desc`(text)、`.chip`(meta)、`.subhead`(title)、`.subhead__tag`(meta)、`.cases-empty`(text)、`.part-card__title`(title)、`.part-card__stamp`(meta)、`.part-card__hero-label`(meta)、`.part-card__cell span`(meta)、`.part-card__cell b`(text)、`.trend-scope button`(meta)、`.trends-tasks-card__title`(title)、`.dashboard__footer`(meta)、`.dashboard__footer-item`(meta)、`.voice-usage-summary`(text)、`.voice-usage-summary b`(text)、`.usage-empty`(text)；验证：文件内不再出现 `--app-size-sm`。
- [x] 2.2 `ActivityTimeline.vue` 的 10 条：`.timeline__title`(title)、`.timeline__empty`(text)、`.timeline-item__action`(text)、`.timeline-item__time`(meta)、`.timeline-item__detail`(text)、`.timeline-item__tag`(meta)、`.timeline-history__action`(text)、`.timeline-history__time`(meta)、`.timeline-history__detail`(text)、`.timeline-history__loading`(meta)；验证：同 2.1。
- [x] 2.3 `TaskResultPanel.vue` 的 11 条与 `StatsCard.vue` 的 1 条（`.stats-card__stat small`→meta）；验证：同 2.1。
- [x] 2.4 保留三处数字档（42 / 24 / 12）与共享件字号不变；验证：`git diff` 中 `KpiCard.vue`、`.part-no__text`、`.stats-card__stat strong` 无改动。

## 3. 门禁

- [x] 3.1 样式门禁；验证：`npm run lint:styles` + `npm run lint:lines` 通过。
- [x] 3.2 静态与单测；验证：`npm run typecheck` + `npm test` 全绿。
- [x] 3.3 规格校验；验证：`openspec validate dashboard-font-scale --strict` 通过。
