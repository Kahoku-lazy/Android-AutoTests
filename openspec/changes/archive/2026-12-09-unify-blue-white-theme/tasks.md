## 1. 基线与门禁

- [x] 1.1 确认 `unify-card-surfaces` / `unify-button-tones` / `unify-tabs` / `unify-tags-tables` 已完成或已合并，`git status` 干净；验证：`openspec list --json` 中相关 change 为 complete 或剩余任务不影响本变更，`npm run lint:styles` 通过
- [x] 1.2 新建 `frontend/tests/surfaces.manifest.json`，登记 15 条生产路由 + 22 个子页（10 FormDialog、5 DetailDrawer、2 Notice/Confirm、5 报告页签）及打开动作；验证：清单条数与 `router.ts` / 组件枚举一致
- [x] 1.3 新增 `npm run test:surfaces` 与断言脚本（纸底 HSL 15–75、字号集合、表头字距、控件三态、`/login` 豁免）；验证：当前代码运行应失败并列出纸底页面，作为红色基线

## 2. L0 令牌与全局皮肤

- [x] 2.1 `tokens.css` 新增 `--app-bg-page: #f3fbfa`；`--app-bg-card` 改白、`--app-bg-subtle` 改 `#eefaf7`、`--app-bg-input` 改白、`--app-highlight` 改 blue-89、`--comp-sheet-bg` 改白；Element 主色/填充/边框改蓝；验证：浏览器计算值为目标十六进制
- [x] 2.2 `style.css` 的 `.el-card` / `.el-table` / `.el-input` / `.el-radio-button` / `.el-switch` / `.doc-section` 改白面 + 1px `#a2d1fe`；去掉输入/表格的 `!important`；验证：新建项目弹窗输入、表格、单选均为白底蓝线
- [x] 2.3 `--font-size-sm` 20→16；`body` 16/400/1.55；表头 18/600 且 `letter-spacing:0`、去 uppercase；`.el-button` / 控制键 16；验证：页面正文 16、表头无字距
- [x] 2.4 侧栏导航 18→16、分组/用户 16→14；`--login-bg` 与登录卡不动；验证：`/login` 截图零 diff，工作台侧栏字号 16

## 3. 共享件与页面

- [x] 3.1 `SketchCard` 标题 20 / 描述 16 / meta 14；`AssistantCard` 名称 20 / 角色 14 / SOP 行 14；`SectionBar` 标题 18 / 计数 14；`DeviceIdentityCell` 名称 16 / meta 14；`EvalPanel` 标题 18 / 行 16 / 状态 14；验证：对应页面实测字号
- [x] 3.2 知识库：模块名 16、描述 16、面板标题 18、页签 16；串口：页签 16、状态 14、标签 16；用例：卡片标题 20、描述 16、工具条标签 16；验证：三页可见纸黄 &lt;3%
- [x] 3.3 报告查看：`.rv-panel` / `.rv-cell` / `.rv-text` / `.rv-calls` 白面 + 1px blue-82、去硬影；`.rv-role__label` 改 blue-89；验证：查看页 5 个页签纸黄 &lt;3%
- [x] 3.4 AI 评测：`.eval-bar` 白底 + blue-89；`.eval-score` / `.eval-method` 改白底 + 6% 语义色；验证：展开评测口径后 3 卡无米色
- [x] 3.5 BUG 详情抽屉 meta 改白/浅薄荷；设备调试条与设备名/meta 按 3.1 收口；验证：抽屉纸黄 &lt;2%
- [x] 3.6 删除 `tokens/dashboard.css`、`tokens/ops-console.css`、`ai-assistant/index.vue` 三处冗余 `--app-bg-card` 覆盖；验证：全仓无“模块白覆盖”

## 4. 子页与清理

- [x] 4.1 `style.css` 弹窗/抽屉壳：body 14→16、form label 14→16、input 14/20→16、footer 键 14→16；验证：任务/端口/知识模块弹窗与 BUG/用例抽屉正文 16
- [x] 4.2 知识库/串口页签 20→16；报告查看调用数 16→14；AI 模式切换 20→18；验证：页签实测 16
- [x] 4.3 除登录页外清掉 `--color-lime-*` 直引；`--app-size-sm` 不再解析 20；验证：`rg` 命中仅剩登录例外与素材声明
- [x] 4.4 修复 AI 聊天输入框被压缩：`session-pane.css` 的 `:deep()` 在普通 CSS 中失效，改为直系类并让 composer 撑满；验证：1440 宽输入框 195→612px，manifest 增加最小宽度断言
- [x] 4.5 OCR 复审修复：控制线层级与焦点对比、登录开关/控制线隔离、匿名登录截图、环境变量凭据、`color(srgb)` 解析、异常关闭浏览器、manifest expect/exceptions 实际断言、`.msg-thumb img` 与 sketch-kit 输入蓝线；验证：`lint:styles`、`typecheck`、`test:surfaces`、`build` 全通过
- [x] 4.6 OCR 二轮复审修复：清理 SketchCard tilt 死代码并同步 P0 单测、StepCard 输入/截图硬边框、草图卡 hover/focus/文字透明度、登录 focus/error、assistant-switch 状态、会话列表白卡、报告仅取 document 行、select disabled/focus 键到 wrapper、项目 id 可配、manifest expectedCounts；验证：最终 OCR 无 high，门禁与 P0 单测通过

## 5. 验收与交付

- [x] 5.1 运行 `cd frontend && npm run lint:styles && npm run typecheck && npm run lint:overlay && npm run lint:float && npm run test:surfaces`；验证：全部通过，manifest 15+22 全绿
- [x] 5.2 输出 1440×900 与 1280×800 截图到 `temps/surfaces/`，复测 4 个高占比页与报告查看 &lt;3%、AI 评测无米色；验证：截图与像素报告
- [x] 5.3 同步前端文档与术语（`frontend/AGENTS.md`、`.agents/docs/glossary/frontend.md`、字体/令牌说明）；验证：`python utils/gen_arch_stats.py --check-md --doc <相关文档>` 或文档自检通过
- [x] 5.4 运行 `openspec validate unify-blue-white-theme --strict`；验证：无错误，准备进入 apply
