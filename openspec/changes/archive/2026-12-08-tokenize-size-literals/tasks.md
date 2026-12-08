## 1. 原子与替换

- [x] 1.1 在 `visual-materials.css` 补 27 个 `--px-*`（5…1120），按数值排序；审查后另补 `--px-7`，素材库声明数 181→209；验证命名命中 G15
- [x] 1.2 脚本扫描消费样式尺寸属性，断言「缺原子 0」；验证 246 处中 228 处纯 px 都有对应原子
- [x] 1.3 替换 228 处纯 px 与函数内 px 段为 `var(--px-*)`；验证尺寸裸 px 扫描为 0（`%`/`vh`/`calc` 除外）
- [x] 1.4 替换 `style.css` 的 50 处裸 px（描边/图标/最小高/阴影偏移，1 处 `@media` 断点例外）；验证该文件非断点裸 px 为 0、6 页指纹无差异

## 2. 门禁与基线

- [x] 2.1 批 8 放行结构性尺寸（纯 `%`/`vh`/`vw`/`vmin`/`vmax`/`fr` 及由其组成的 calc/min/max）；验证 `width: 55%`、`max-height: 60vh` 不计入
- [x] 2.2 批 6d 文件列表加入 `style.css`；验证该文件写回一处裸 px 时 exit 1
- [x] 2.3 运行 `--update-baseline` 重生成基线（实际 332→65）；验证尺寸组基线为 0、总数为 65
- [x] 2.4 负向用例：新增 `width: 7px` 且无原子时失败；撤销后通过

## 3. 文档与验证

- [x] 3.1 更新 `.agents/lint/frontend-style.md`：尺寸走 `--px-*`、结构性例外、`style.css` 纳入 6d；更新 `frontend/AGENTS.md` §5 现状
- [x] 3.2 `npm run lint:styles`、`npm run typecheck`、`npm test`、`npm run build` 四项全绿
- [x] 3.3 系统 Edge + 真实后端 6 页改前/改后指纹 0 差异、控制台 0 报错
- [x] 3.4 `openspec validate tokenize-size-literals` 通过；`python -m run check` 33/33；任务全部勾选
